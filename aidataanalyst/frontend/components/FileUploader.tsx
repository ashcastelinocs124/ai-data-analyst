"use client";

import { useCallback } from "react";
import { useDropzone } from "react-dropzone";

interface FileUploaderProps {
  onUpload: (file: File) => void;
  uploadedFiles: { filename: string; file_type: string }[];
  isUploading: boolean;
}

const ACCEPTED_TYPES: Record<string, string[]> = {
  "text/csv": [".csv"],
  "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": [".xlsx"],
  "application/vnd.ms-excel": [".xls"],
  "application/vnd.openxmlformats-officedocument.presentationml.presentation": [".pptx"],
  "application/pdf": [".pdf"],
};

const TYPE_LABELS: Record<string, string> = {
  csv: "CSV",
  excel: "XLS",
  pptx: "PPT",
  pdf: "PDF",
};

export default function FileUploader({ onUpload, uploadedFiles, isUploading }: FileUploaderProps) {
  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      if (acceptedFiles.length > 0) {
        onUpload(acceptedFiles[0]);
      }
    },
    [onUpload],
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: ACCEPTED_TYPES,
    multiple: false,
    disabled: isUploading,
  });

  return (
    <div className="flex flex-col h-full p-4">
      <h2 className="text-xs font-semibold text-emerald-600/70 uppercase tracking-wider mb-4">
        Files
      </h2>

      <div className="space-y-2 mb-4">
        {uploadedFiles.map((f, i) => (
          <div key={i} className="flex items-center gap-2 p-2.5 bg-emerald-900/20 border border-emerald-900/30 rounded-lg text-sm">
            <span className="text-[10px] font-semibold text-emerald-500 bg-emerald-900/40 px-1.5 py-0.5 rounded">
              {TYPE_LABELS[f.file_type] || f.file_type.toUpperCase()}
            </span>
            <span className="truncate text-emerald-300/80 text-xs">{f.filename}</span>
          </div>
        ))}
      </div>

      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-all duration-200
          ${isDragActive ? "border-emerald-500 bg-emerald-900/20" : "border-emerald-800/30 hover:border-emerald-700/50 hover:bg-emerald-900/10"}
          ${isUploading ? "opacity-50 cursor-not-allowed" : ""}`}
      >
        <input {...getInputProps()} />
        {isUploading ? (
          <div className="flex flex-col items-center gap-2">
            <div className="w-5 h-5 border-2 border-emerald-500 border-t-transparent rounded-full animate-spin" />
            <p className="text-sm text-emerald-500/70">Uploading...</p>
          </div>
        ) : isDragActive ? (
          <p className="text-sm text-emerald-400">Drop file here</p>
        ) : (
          <div>
            <svg className="w-8 h-8 text-emerald-700/50 mx-auto mb-2" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5" />
            </svg>
            <p className="text-sm text-emerald-500/70">Drop a file or click to browse</p>
            <p className="text-xs text-emerald-700/50 mt-1">CSV, Excel, PowerPoint, PDF</p>
          </div>
        )}
      </div>
    </div>
  );
}
