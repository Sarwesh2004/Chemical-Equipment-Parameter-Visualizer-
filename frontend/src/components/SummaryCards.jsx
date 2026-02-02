function SummaryCards({ summary }) {
    if (!summary) {
        return null;
    }

    const stats = [
        {
            icon: '📦',
            iconClass: 'blue',
            value: summary.total_count || 0,
            label: 'Total Equipment'
        },
        {
            icon: '💨',
            iconClass: 'green',
            value: summary.avg_flowrate?.toFixed(1) || '0',
            label: 'Avg Flowrate'
        },
        {
            icon: '🔥',
            iconClass: 'purple',
            value: `${summary.avg_pressure?.toFixed(1) || '0'}`,
            label: 'Avg Pressure'
        },
        {
            icon: '🌡️',
            iconClass: 'orange',
            value: `${summary.avg_temperature?.toFixed(1) || '0'}°`,
            label: 'Avg Temperature'
        }
    ];

    return (
        <>
            {stats.map((stat, index) => (
                <div className="stat-card" key={index}>
                    <div className={`stat-icon ${stat.iconClass}`}>
                        {stat.icon}
                    </div>
                    <div className="stat-value">{stat.value}</div>
                    <div className="stat-label">{stat.label}</div>
                </div>
            ))}
        </>
    );
}

export default SummaryCards;
