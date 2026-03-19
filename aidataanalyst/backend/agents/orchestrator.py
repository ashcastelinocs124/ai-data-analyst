import json

import pandas as pd
from openai import OpenAI

from agents.sandbox_agent import SandboxAgent
from colab.client import ColabMCPClient
from colab.executor import ColabExecutor
from sessions.manager import SessionManager
from models.schemas import AnalysisResult


SUGGEST_PROMPT = (
    "You are a data analyst assistant. Based on the dataset description and conversation "
    "context below, suggest 3-5 insightful analysis questions the user might want to explore. "
    "Each suggestion should have a short title (under 60 chars) and a one-sentence description. "
    "Return JSON: {\"suggestions\": [{\"title\": \"...\", \"description\": \"...\"}]}"
)

REWRITE_PROMPT = (
    "You are a business communications editor. Rewrite the following data analysis "
    "output to be polished and business-friendly. Keep all numbers, facts, and insights "
    "accurate. Use clear headings, bullet points, and professional tone. "
    "Do not add information that isn't in the original. Keep it concise. "
    "Return the rewritten text in markdown format."
)


class OrchestratorAgent:
    def __init__(self, session_manager: SessionManager, model: str = "gpt-5", rewrite_model: str = "gpt-4o-mini"):
        self.session_manager = session_manager
        self.model = model
        self.rewrite_model = rewrite_model
        self._colab_clients: dict[str, ColabMCPClient] = {}

    async def _get_executor(self, session_id: str) -> ColabExecutor:
        """Create (and connect) a ColabMCPClient for this session if needed,
        then return a ColabExecutor wrapping it."""
        if session_id not in self._colab_clients:
            client = ColabMCPClient()
            await client.connect()
            self._colab_clients[session_id] = client

        chart_dir = self.session_manager.get_chart_dir(session_id)
        return ColabExecutor(client=self._colab_clients[session_id], chart_dir=chart_dir)

    async def _rewrite(self, raw_summary: str, on_status=None) -> str:
        """Rewrite raw agent output into business-friendly language using a small model."""
        if on_status:
            await on_status("Polishing response...")
        client = OpenAI()
        response = client.chat.completions.create(
            model=self.rewrite_model,
            messages=[
                {"role": "system", "content": REWRITE_PROMPT},
                {"role": "user", "content": raw_summary},
            ],
        )
        return response.choices[0].message.content or raw_summary

    async def generate_suggestions(self, session_id: str) -> dict:
        """Generate smart analysis suggestions based on uploaded data and chat history.

        Returns a dict with 'suggestions' (list of {title, description}) and
        'preview' ({filename, rows, columns, column_info}) or None.
        """
        state = self.session_manager.get_session(session_id)
        if state is None:
            raise ValueError(f"Session {session_id} not found")

        data_files = self.session_manager.get_data_files(session_id)
        if not data_files:
            return {"suggestions": [], "preview": None}

        # Build data description from stored files
        data_descriptions: list[str] = []
        preview = None

        for name, path in data_files.items():
            if path.endswith(".pkl"):
                try:
                    df = pd.read_pickle(path)
                except Exception:
                    continue

                # Build column info with sample values
                col_info = []
                for col in df.columns:
                    samples = df[col].dropna().head(3).tolist()
                    sample_str = ", ".join(str(v) for v in samples)
                    col_info.append(f"  - {col} ({df[col].dtype}): e.g. {sample_str}")

                desc = f"Dataset '{name}' ({df.shape[0]} rows, {df.shape[1]} columns):\n"
                desc += "\n".join(col_info)
                data_descriptions.append(desc)

                # Use the first pickle file for preview
                if preview is None:
                    preview = {
                        "filename": name,
                        "rows": df.shape[0],
                        "columns": df.shape[1],
                        "column_info": [
                            {"name": str(col), "dtype": str(df[col].dtype)}
                            for col in df.columns
                        ],
                    }
            else:
                # Text file — include a snippet in the description
                try:
                    with open(path, "r") as f:
                        snippet = f.read(500)
                    data_descriptions.append(
                        f"Document '{name}' (text):\n  {snippet[:200]}..."
                    )
                except Exception:
                    continue

        # Build the user message with data context and chat history
        user_content = "Dataset information:\n" + "\n\n".join(data_descriptions)

        # Include last 5 chat messages for conversation context
        if state.messages:
            recent = state.messages[-5:]
            chat_lines = [f"{m.role}: {m.content}" for m in recent]
            user_content += "\n\nRecent conversation:\n" + "\n".join(chat_lines)

        client = OpenAI()
        response = client.chat.completions.create(
            model=self.rewrite_model,
            messages=[
                {"role": "system", "content": SUGGEST_PROMPT},
                {"role": "user", "content": user_content},
            ],
            response_format={"type": "json_object"},
        )

        raw = response.choices[0].message.content or '{"suggestions": []}'
        try:
            parsed = json.loads(raw)
            suggestions = parsed.get("suggestions", [])
        except json.JSONDecodeError:
            suggestions = []

        # Always append "Full overview" as the last suggestion
        suggestions.append({
            "title": "Full overview",
            "description": "Comprehensive analysis of all dimensions",
        })

        return {"suggestions": suggestions, "preview": preview}

    async def handle_upload(self, session_id: str, on_status=None) -> AnalysisResult:
        state = self.session_manager.get_session(session_id)
        if state is None:
            raise ValueError(f"Session {session_id} not found")

        data_files = self.session_manager.get_data_files(session_id)
        if not data_files:
            return AnalysisResult(summary="No data files found to analyze.", steps=[], chart_paths=[])

        file_list = ", ".join(data_files.keys())
        task = (
            f"Analyze the uploaded data. Available dataframes: {file_list}. "
            "Provide a comprehensive summary including: data overview, key statistics, "
            "notable patterns or trends, any data quality issues, and actionable insights."
        )

        executor = await self._get_executor(session_id)
        agent = SandboxAgent(
            data_files=data_files,
            data_dir=self.session_manager.get_data_dir(session_id),
            chart_dir=self.session_manager.get_chart_dir(session_id),
            model=self.model,
            executor=executor,
        )

        result = await agent.analyze(task, on_status=on_status)
        result.summary = await self._rewrite(result.summary, on_status)
        self.session_manager.add_message(session_id, "assistant", result.summary, result.chart_paths)
        return result

    async def _chat_without_data(self, session_id: str, question: str, on_status=None) -> AnalysisResult:
        """Direct LLM chat for sessions without uploaded data files."""
        state = self.session_manager.get_session(session_id)

        if on_status:
            await on_status("Thinking...")

        messages = [
            {"role": "system", "content": (
                "You are an AI data analyst assistant. You can answer general questions, "
                "help with data analysis concepts, and provide guidance. "
                "If the user uploads data files, you'll be able to analyze them directly. "
                "For now, respond helpfully to their question."
            )},
        ]
        # Include recent conversation history
        for m in state.messages[-10:]:
            messages.append({"role": m.role, "content": m.content})

        client = OpenAI()
        response = client.chat.completions.create(
            model=self.model,
            messages=messages,
        )
        answer = response.choices[0].message.content or "I couldn't generate a response."
        return AnalysisResult(summary=answer, steps=[], chart_paths=[])

    async def handle_question(self, session_id: str, question: str, on_status=None) -> AnalysisResult:
        state = self.session_manager.get_session(session_id)
        if state is None:
            raise ValueError(f"Session {session_id} not found")

        self.session_manager.add_message(session_id, "user", question)
        data_files = self.session_manager.get_data_files(session_id)

        # No data files — use direct LLM chat (no executor needed)
        if not data_files:
            result = await self._chat_without_data(session_id, question, on_status)
            self.session_manager.add_message(session_id, "assistant", result.summary, result.chart_paths)
            return result

        history = "\n".join(
            f"{m.role}: {m.content}" for m in state.messages[-10:]
        )

        task = (
            f"Previous conversation:\n{history}\n\n"
            f"User question: {question}\n\n"
            "Answer the question using the available data. Write and execute code to get precise answers."
        )

        executor = await self._get_executor(session_id)
        agent = SandboxAgent(
            data_files=data_files,
            data_dir=self.session_manager.get_data_dir(session_id),
            chart_dir=self.session_manager.get_chart_dir(session_id),
            model=self.model,
            executor=executor,
        )

        result = await agent.analyze(task, on_status=on_status)
        result.summary = await self._rewrite(result.summary, on_status)
        self.session_manager.add_message(session_id, "assistant", result.summary, result.chart_paths)
        return result
