from agents.sandbox_agent import SandboxAgent
from colab.client import ColabMCPClient
from colab.executor import ColabExecutor
from sessions.manager import SessionManager
from models.schemas import AnalysisResult


class OrchestratorAgent:
    def __init__(self, session_manager: SessionManager, model: str = "gpt-4o"):
        self.session_manager = session_manager
        self.model = model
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
        self.session_manager.add_message(session_id, "assistant", result.summary, result.chart_paths)
        return result

    async def handle_question(self, session_id: str, question: str, on_status=None) -> AnalysisResult:
        state = self.session_manager.get_session(session_id)
        if state is None:
            raise ValueError(f"Session {session_id} not found")

        self.session_manager.add_message(session_id, "user", question)
        data_files = self.session_manager.get_data_files(session_id)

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
        self.session_manager.add_message(session_id, "assistant", result.summary, result.chart_paths)
        return result
