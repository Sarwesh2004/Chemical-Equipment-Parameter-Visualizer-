function UploadHistory({ history, activeId, onSelect }) {
    if (!history || history.length === 0) {
        return (
            <div className="history-card">
                <div className="history-header">
                    <h3 className="history-title">📜 Upload History</h3>
                </div>
                <div className="history-empty">
                    <p>No uploads yet</p>
                    <p style={{ fontSize: '0.8rem', marginTop: '8px' }}>
                        Upload a CSV file to get started
                    </p>
                </div>
            </div>
        );
    }

    const formatDate = (dateString) => {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    return (
        <div className="history-card">
            <div className="history-header">
                <h3 className="history-title">📜 Upload History</h3>
                <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                    Last {history.length}
                </span>
            </div>
            <div className="history-list">
                {history.map((item) => (
                    <div
                        key={item.id}
                        className={`history-item ${activeId === item.id ? 'active' : ''}`}
                        onClick={() => onSelect(item.id)}
                    >
                        <div className="history-filename">
                            📄 {item.filename}
                        </div>
                        <div className="history-meta">
                            <span>🕐 {formatDate(item.uploaded_at)}</span>
                            <span>📊 {item.total_records} records</span>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}

export default UploadHistory;
