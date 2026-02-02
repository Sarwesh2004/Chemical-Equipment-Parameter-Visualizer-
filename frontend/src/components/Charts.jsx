import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    BarElement,
    PointElement,
    LineElement,
    ArcElement,
    Title,
    Tooltip,
    Legend,
    Filler,
} from 'chart.js';
import { Bar, Pie, Line, Scatter } from 'react-chartjs-2';

// Register Chart.js components
ChartJS.register(
    CategoryScale,
    LinearScale,
    BarElement,
    PointElement,
    LineElement,
    ArcElement,
    Title,
    Tooltip,
    Legend,
    Filler
);

const chartColors = {
    primary: 'rgba(99, 102, 241, 0.8)',
    secondary: 'rgba(139, 92, 246, 0.8)',
    accent: 'rgba(168, 85, 247, 0.8)',
    success: 'rgba(16, 185, 129, 0.8)',
    warning: 'rgba(245, 158, 11, 0.8)',
    error: 'rgba(239, 68, 68, 0.8)',
    info: 'rgba(59, 130, 246, 0.8)',
    pink: 'rgba(236, 72, 153, 0.8)',
};

const chartDefaults = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            labels: {
                color: '#f0f4ff',
                font: { family: 'Inter', size: 12 }
            }
        }
    },
    scales: {
        x: {
            ticks: { color: '#8892a8' },
            grid: { color: 'rgba(255,255,255,0.1)' }
        },
        y: {
            ticks: { color: '#8892a8' },
            grid: { color: 'rgba(255,255,255,0.1)' }
        }
    }
};

export function FlowrateChart({ equipment }) {
    if (!equipment || equipment.length === 0) return null;

    const data = {
        labels: equipment.map(e => e.name),
        datasets: [{
            label: 'Flowrate',
            data: equipment.map(e => e.flowrate),
            backgroundColor: equipment.map((_, i) =>
                i % 2 === 0 ? chartColors.primary : chartColors.secondary
            ),
            borderRadius: 8,
        }]
    };

    return (
        <div className="chart-container">
            <h4 className="chart-title">📊 Flowrate by Equipment</h4>
            <Bar data={data} options={{
                ...chartDefaults,
                plugins: { ...chartDefaults.plugins, legend: { display: false } }
            }} />
        </div>
    );
}

export function TypeDistributionChart({ summary }) {
    if (!summary?.type_distribution) return null;

    const types = Object.keys(summary.type_distribution);
    const counts = Object.values(summary.type_distribution);
    const colors = [
        chartColors.primary,
        chartColors.success,
        chartColors.warning,
        chartColors.error,
        chartColors.secondary,
        chartColors.pink
    ];

    const data = {
        labels: types,
        datasets: [{
            data: counts,
            backgroundColor: colors.slice(0, types.length),
            borderWidth: 2,
            borderColor: '#1a2235',
        }]
    };

    return (
        <div className="chart-container">
            <h4 className="chart-title">🥧 Equipment Type Distribution</h4>
            <Pie data={data} options={{
                ...chartDefaults,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { color: '#f0f4ff', font: { family: 'Inter', size: 11 } }
                    }
                }
            }} />
        </div>
    );
}

export function TemperatureChart({ equipment }) {
    if (!equipment || equipment.length === 0) return null;

    const data = {
        labels: equipment.map(e => e.name),
        datasets: [{
            label: 'Temperature',
            data: equipment.map(e => e.temperature),
            borderColor: chartColors.error,
            backgroundColor: 'rgba(239, 68, 68, 0.1)',
            fill: true,
            tension: 0.4,
            pointBackgroundColor: chartColors.error,
            pointRadius: 4,
        }]
    };

    return (
        <div className="chart-container">
            <h4 className="chart-title">🌡️ Temperature Trends</h4>
            <Line data={data} options={chartDefaults} />
        </div>
    );
}

export function PressureFlowrateChart({ equipment }) {
    if (!equipment || equipment.length === 0) return null;

    const data = {
        datasets: [{
            label: 'Pressure vs Flowrate',
            data: equipment.map(e => ({ x: e.flowrate, y: e.pressure })),
            backgroundColor: chartColors.accent,
            pointRadius: 8,
            pointHoverRadius: 10,
        }]
    };

    return (
        <div className="chart-container">
            <h4 className="chart-title">📈 Pressure vs Flowrate</h4>
            <Scatter data={data} options={{
                ...chartDefaults,
                scales: {
                    x: {
                        ...chartDefaults.scales.x,
                        title: { display: true, text: 'Flowrate', color: '#8892a8' }
                    },
                    y: {
                        ...chartDefaults.scales.y,
                        title: { display: true, text: 'Pressure', color: '#8892a8' }
                    }
                }
            }} />
        </div>
    );
}
