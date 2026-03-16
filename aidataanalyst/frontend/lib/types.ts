export interface FileMetadata {
  filename: string;
  file_type: string;
  size_bytes: number;
}

export interface DataFrameInfo {
  name: string;
  columns: string[];
  dtypes: Record<string, string>;
  shape: [number, number];
  sample_rows: Record<string, unknown>[];
}

export interface ParsedFile {
  metadata: FileMetadata;
  dataframes: Record<string, DataFrameInfo>;
  text_content: string | null;
}

export interface UploadResponse {
  session_id: string;
  file: ParsedFile;
}

export interface AnalysisStep {
  description: string;
  code: string;
  output: string;
  success: boolean;
  chart_path: string | null;
}

export interface AnalysisResult {
  summary: string;
  steps: AnalysisStep[];
  chart_paths: string[];
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  charts: string[];
}

export interface SessionState {
  session_id: string;
  files: ParsedFile[];
  messages: ChatMessage[];
}
