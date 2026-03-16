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
      <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-4">Files</h2>

      <div className="space-y-2 mb-4">
        {uploadedFiles.map((f, i) => (
          <div key={i} className="flex items-center gap-2 p-2 bg-gray-50 rounded text-sm">
            <span className="text-gray-400">
              {f.file_type === "csv" ? "CSV" : f.file_type === "excel" ? "XLS" : f.file_type === "pptx" ? "PPT" : "PDF"}
            </span>
            <span className="truncate">{f.filename}</span>
          </div>
        ))}
      </div>

      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors
          ${isDragActive ? "border-blue-500 bg-blue-50" : "border-gray-300 hover:border-gray-400"}
          ${isUploading ? "opacity-50 cursor-not-allowed" : ""}`}
      >
        <input {...getInputProps()} />
        {isUploading ? (
          <p className="text-sm text-gray-500">Uploading...</p>
        ) : isDragActive ? (
          <p className="text-sm text-blue-600">Drop file here</p>
        ) : (
          <div>
            <p className="text-sm text-gray-600">Drop a file here or click to browse</p>
            <p className="text-xs text-gray-400 mt-1">CSV, Excel, PowerPoint, PDF</p>
          </div>
        )}
      </div>
    </div>
  );
}
