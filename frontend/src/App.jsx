import { useState, useEffect } from 'react';
import FileUpload from './components/FileUpload';
import DataTable from './components/DataTable';
import SummaryCards from './components/SummaryCards';
import UploadHistory from './components/UploadHistory';
import LoginModal from './components/LoginModal';
import { FlowrateChart, TypeDistributionChart, TemperatureChart, PressureFlowrateChart } from './components/Charts';
import { dataAPI, reportAPI, authAPI } from './services/api';

function App() {
    const [user, setUser] = useState(null);
    const [showLogin, setShowLogin] = useState(false);
    const [equipment, setEquipment] = useState([]);
    const [summary, setSummary] = useState(null);
    const [history, setHistory] = useState([]);
    const [activeUploadId, setActiveUploadId] = useState(null);
    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState(null);

    // Check for saved user on mount
    useEffect(() => {
        const savedUser = localStorage.getItem('user');
        if (savedUser) {
            setUser(JSON.parse(savedUser));
        }
        fetchHistory();
    }, []);

    const fetchHistory = async () => {
        try {
            const response = await dataAPI.getHistory();
            setHistory(response.data);
            if (response.data.length > 0 && !activeUploadId) {
                loadUploadData(response.data[0].id);
            }
        } catch (err) {
            console.error('Error fetching history:', err);
        }
    };

    const loadUploadData = async (uploadId) => {
        setLoading(true);
        setActiveUploadId(uploadId);
        try {
            const [equipmentRes, summaryRes] = await Promise.all([
                dataAPI.getEquipment(uploadId),
                dataAPI.getSummary(uploadId)
            ]);
            setEquipment(equipmentRes.data);
            setSummary(summaryRes.data);
        } catch (err) {
            console.error('Error loading data:', err);
            showMessage('Error loading data', 'error');
        } finally {
            setLoading(false);
        }
    };

    const handleUploadSuccess = (data) => {
        showMessage(`Successfully uploaded ${data.records} equipment records!`, 'success');
        setActiveUploadId(data.upload_id);
        setSummary(data.summary);
        fetchHistory();
        loadUploadData(data.upload_id);
    };

    const handleLogin = (userData) => {
        setUser(userData);
        setShowLogin(false);
        fetchHistory();
    };

    const handleLogout = async () => {
        try {
            await authAPI.logout();
        } catch (err) {
            // Ignore logout errors
        }
        localStorage.removeItem('authToken');
        localStorage.removeItem('user');
        setUser(null);
        setEquipment([]);
        setSummary(null);
        setHistory([]);
        setActiveUploadId(null);
    };

    const handleDownloadPDF = async () => {
        try {
            showMessage('Generating PDF report...', 'info');
            await reportAPI.downloadPDF(activeUploadId);
            showMessage('PDF downloaded successfully!', 'success');
        } catch (err) {
            showMessage('Error generating PDF', 'error');
        }
    };

    const showMessage = (text, type = 'info') => {
        setMessage({ text, type });
        setTimeout(() => setMessage(null), 4000);
    };

    return (
        <div className="app">
            {/* Header */}
            <header className="header">
                <div className="header-content">
                    <div className="logo">
                        <div className="logo-icon">⚗️</div>
                        <h1>Chemical Equipment Visualizer</h1>
                    </div>

                    <div className="header-actions">
                        {activeUploadId && (
                            <button className="btn btn-secondary" onClick={handleDownloadPDF}>
                                📄 Download PDF
                            </button>
                        )}

                        {user ? (
                            <>
                                <span style={{ color: 'var(--text-secondary)' }}>
                                    👤 {user.username}
                                </span>
                                <button className="btn btn-ghost" onClick={handleLogout}>
                                    Logout
                                </button>
                            </>
                        ) : (
                            <button className="btn btn-primary" onClick={() => setShowLogin(true)}>
                                🔐 Login
                            </button>
                        )}
                    </div>
                </div>
            </header>

            {/* Main Content */}
            <main className="main-content">
                <div className="container">
                    {/* Alert Message */}
                    {message && (
                        <div className={`alert alert-${message.type}`}>
                            {message.type === 'success' && '✅'}
                            {message.type === 'error' && '❌'}
                            {message.type === 'info' && 'ℹ️'}
                            {message.text}
                        </div>
                    )}

                    <div className="dashboard-grid">
                        {/* Upload Section */}
                        <section className="upload-section">
                            <FileUpload onUploadSuccess={handleUploadSuccess} />
                        </section>

                        {/* Summary Stats */}
                        {summary && (
                            <section className="stats-section">
                                <SummaryCards summary={summary} />
                            </section>
                        )}

                        {/* Charts Section */}
                        {equipment.length > 0 && (
                            <section className="charts-section">
                                <FlowrateChart equipment={equipment} />
                                <TypeDistributionChart summary={summary} />
                                <TemperatureChart equipment={equipment} />
                                <PressureFlowrateChart equipment={equipment} />
                            </section>
                        )}

                        {/* History Sidebar */}
                        <section className="sidebar-section">
                            <UploadHistory
                                history={history}
                                activeId={activeUploadId}
                                onSelect={loadUploadData}
                            />
                        </section>

                        {/* Data Table */}
                        {equipment.length > 0 && (
                            <section className="table-section">
                                <div className="card">
                                    <div className="card-header">
                                        <h3 className="card-title">📋 Equipment Data</h3>
                                        <span style={{ color: 'var(--text-muted)' }}>
                                            {equipment.length} records
                                        </span>
                                    </div>
                                    <DataTable equipment={equipment} />
                                </div>
                            </section>
                        )}
                    </div>
                </div>
            </main>

            {/* Loading Overlay */}
            {loading && (
                <div className="modal-overlay">
                    <div className="spinner" style={{ width: '60px', height: '60px' }}></div>
                </div>
            )}

            {/* Login Modal */}
            {showLogin && (
                <LoginModal
                    onClose={() => setShowLogin(false)}
                    onLogin={handleLogin}
                />
            )}
        </div>
    );
}

export default App;
