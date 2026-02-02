import { useState, useRef } from 'react';
import { uploadAPI } from '../services/api';

function FileUpload({ onUploadSuccess }) {
    const [isDragging, setIsDragging] = useState(false);
    const [isUploading, setIsUploading] = useState(false);
    const [error, setError] = useState(null);
    const fileInputRef = useRef(null);

    const handleDragOver = (e) => {
        e.preventDefault();
        setIsDragging(true);
    };

    const handleDragLeave = (e) => {
        e.preventDefault();
        setIsDragging(false);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setIsDragging(false);
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    };

    const handleFileSelect = (e) => {
        const files = e.target.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    };

    const handleFile = async (file) => {
        if (!file.name.endsWith('.csv')) {
            setError('Please upload a CSV file');
            return;
        }

        setIsUploading(true);
        setError(null);

        try {
            const response = await uploadAPI.uploadCSV(file);
            onUploadSuccess(response.data);
        } catch (err) {
            setError(err.response?.data?.error || 'Error uploading file');
        } finally {
            setIsUploading(false);
        }
    };

    const handleClick = () => {
        fileInputRef.current?.click();
    };

    return (
        <div
            className={`upload-zone ${isDragging ? 'drag-over' : ''} ${isUploading ? 'uploading' : ''}`}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            onClick={handleClick}
        >
            <input
                ref={fileInputRef}
                type="file"
                accept=".csv"
                onChange={handleFileSelect}
                className="upload-input"
            />

            <div className="upload-icon">
                {isUploading ? (
                    <div className="spinner" style={{ width: '36px', height: '36px' }}></div>
                ) : (
                    '📁'
                )}
            </div>

            <h3 className="upload-title">
                {isUploading ? 'Uploading...' : 'Drop your CSV file here'}
            </h3>

            <p className="upload-subtitle">
                or click to browse. Supports Equipment Name, Type, Flowrate, Pressure, Temperature columns
            </p>

            {error && (
                <div className="alert alert-error" style={{ marginTop: '20px', justifyContent: 'center' }}>
                    ⚠️ {error}
                </div>
            )}

            <button className="btn btn-primary" onClick={(e) => { e.stopPropagation(); handleClick(); }}>
                📤 Select File
            </button>
        </div>
    );
}

export default FileUpload;
