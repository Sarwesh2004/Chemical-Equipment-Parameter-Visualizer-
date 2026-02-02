function DataTable({ equipment }) {
    if (!equipment || equipment.length === 0) {
        return (
            <div className="empty-state">
                <div className="empty-icon">📊</div>
                <h3 className="empty-title">No Data Available</h3>
                <p className="empty-description">Upload a CSV file to view equipment data</p>
            </div>
        );
    }

    const getTypeClass = (type) => {
        const typeMap = {
            'Pump': 'type-pump',
            'Valve': 'type-valve',
            'Compressor': 'type-compressor',
            'HeatExchanger': 'type-heatexchanger',
            'Reactor': 'type-reactor',
            'Condenser': 'type-condenser',
        };
        return typeMap[type] || 'type-pump';
    };

    return (
        <div className="table-container">
            <table className="data-table">
                <thead>
                    <tr>
                        <th>Equipment Name</th>
                        <th>Type</th>
                        <th>Flowrate</th>
                        <th>Pressure</th>
                        <th>Temperature</th>
                    </tr>
                </thead>
                <tbody>
                    {equipment.map((item, index) => (
                        <tr key={item.id || index}>
                            <td className="equipment-name">{item.name}</td>
                            <td>
                                <span className={`equipment-type ${getTypeClass(item.type)}`}>
                                    {item.type}
                                </span>
                            </td>
                            <td>{item.flowrate?.toFixed(1)}</td>
                            <td>{item.pressure?.toFixed(1)}</td>
                            <td>{item.temperature?.toFixed(1)}°</td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
}

export default DataTable;
