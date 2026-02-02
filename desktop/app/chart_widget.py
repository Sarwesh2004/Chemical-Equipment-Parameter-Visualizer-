"""
Chart Widget with Matplotlib visualizations
"""
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTabWidget
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt


# Set dark style for matplotlib
plt.style.use('dark_background')


class MplCanvas(FigureCanvas):
    """Matplotlib canvas widget"""
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi, facecolor='#1a2235')
        self.axes = self.fig.add_subplot(111)
        self.axes.set_facecolor('#1a2235')
        super().__init__(self.fig)
        self.fig.tight_layout(pad=2)


class ChartWidget(QWidget):
    """Widget containing all chart visualizations"""
    def __init__(self):
        super().__init__()
        self.equipment_data = []
        self.summary_data = {}
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Tab widget for different charts
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                background-color: #1a2235;
            }
            QTabBar::tab {
                background-color: #121829;
                color: #8892a8;
                padding: 10px 20px;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-bottom: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }
            QTabBar::tab:selected {
                background-color: #1a2235;
                color: #f0f4ff;
                border-bottom: 2px solid #6366f1;
            }
            QTabBar::tab:hover:!selected {
                background-color: #232d45;
            }
        """)
        
        # Create chart canvases
        self.flowrate_canvas = MplCanvas()
        self.type_canvas = MplCanvas()
        self.temperature_canvas = MplCanvas()
        self.scatter_canvas = MplCanvas()
        
        # Add tabs
        self.tab_widget.addTab(self.flowrate_canvas, "📊 Flowrate")
        self.tab_widget.addTab(self.type_canvas, "🥧 Type Distribution")
        self.tab_widget.addTab(self.temperature_canvas, "🌡️ Temperature")
        self.tab_widget.addTab(self.scatter_canvas, "📈 Pressure vs Flowrate")
        
        layout.addWidget(self.tab_widget)
    
    def update_charts(self, equipment_data, summary_data):
        """Update all charts with new data"""
        self.equipment_data = equipment_data
        self.summary_data = summary_data
        
        self.draw_flowrate_chart()
        self.draw_type_distribution()
        self.draw_temperature_chart()
        self.draw_scatter_chart()
    
    def draw_flowrate_chart(self):
        """Draw bar chart for flowrate"""
        ax = self.flowrate_canvas.axes
        ax.clear()
        
        if not self.equipment_data:
            ax.text(0.5, 0.5, 'No data available', ha='center', va='center',
                   color='#8892a8', fontsize=12, transform=ax.transAxes)
            self.flowrate_canvas.draw()
            return
        
        names = [eq['name'] for eq in self.equipment_data]
        flowrates = [eq['flowrate'] for eq in self.equipment_data]
        
        colors = ['#6366f1' if i % 2 == 0 else '#8b5cf6' for i in range(len(names))]
        bars = ax.bar(range(len(names)), flowrates, color=colors, edgecolor='none')
        
        ax.set_xticks(range(len(names)))
        ax.set_xticklabels(names, rotation=45, ha='right', fontsize=8, color='#8892a8')
        ax.set_ylabel('Flowrate', color='#8892a8')
        ax.set_title('Flowrate by Equipment', color='#f0f4ff', fontsize=12, fontweight='bold')
        ax.tick_params(colors='#8892a8')
        ax.spines['bottom'].set_color('#3d4a66')
        ax.spines['left'].set_color('#3d4a66')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        self.flowrate_canvas.fig.tight_layout()
        self.flowrate_canvas.draw()
    
    def draw_type_distribution(self):
        """Draw pie chart for equipment type distribution"""
        ax = self.type_canvas.axes
        ax.clear()
        
        type_dist = self.summary_data.get('type_distribution', {})
        if not type_dist:
            ax.text(0.5, 0.5, 'No data available', ha='center', va='center',
                   color='#8892a8', fontsize=12, transform=ax.transAxes)
            self.type_canvas.draw()
            return
        
        labels = list(type_dist.keys())
        sizes = list(type_dist.values())
        colors = ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899']
        
        wedges, texts, autotexts = ax.pie(
            sizes, labels=labels, autopct='%1.1f%%',
            colors=colors[:len(labels)],
            textprops={'color': '#f0f4ff', 'fontsize': 10},
            wedgeprops={'edgecolor': '#1a2235', 'linewidth': 2}
        )
        
        for autotext in autotexts:
            autotext.set_color('#f0f4ff')
            autotext.set_fontsize(9)
        
        ax.set_title('Equipment Type Distribution', color='#f0f4ff', fontsize=12, fontweight='bold')
        
        self.type_canvas.fig.tight_layout()
        self.type_canvas.draw()
    
    def draw_temperature_chart(self):
        """Draw line chart for temperature trends"""
        ax = self.temperature_canvas.axes
        ax.clear()
        
        if not self.equipment_data:
            ax.text(0.5, 0.5, 'No data available', ha='center', va='center',
                   color='#8892a8', fontsize=12, transform=ax.transAxes)
            self.temperature_canvas.draw()
            return
        
        names = [eq['name'] for eq in self.equipment_data]
        temperatures = [eq['temperature'] for eq in self.equipment_data]
        
        ax.fill_between(range(len(names)), temperatures, alpha=0.3, color='#ef4444')
        ax.plot(range(len(names)), temperatures, color='#ef4444', linewidth=2, marker='o', markersize=6)
        
        ax.set_xticks(range(len(names)))
        ax.set_xticklabels(names, rotation=45, ha='right', fontsize=8, color='#8892a8')
        ax.set_ylabel('Temperature', color='#8892a8')
        ax.set_title('Temperature Trends', color='#f0f4ff', fontsize=12, fontweight='bold')
        ax.tick_params(colors='#8892a8')
        ax.spines['bottom'].set_color('#3d4a66')
        ax.spines['left'].set_color('#3d4a66')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(True, alpha=0.2, color='#3d4a66')
        
        self.temperature_canvas.fig.tight_layout()
        self.temperature_canvas.draw()
    
    def draw_scatter_chart(self):
        """Draw scatter plot for pressure vs flowrate"""
        ax = self.scatter_canvas.axes
        ax.clear()
        
        if not self.equipment_data:
            ax.text(0.5, 0.5, 'No data available', ha='center', va='center',
                   color='#8892a8', fontsize=12, transform=ax.transAxes)
            self.scatter_canvas.draw()
            return
        
        flowrates = [eq['flowrate'] for eq in self.equipment_data]
        pressures = [eq['pressure'] for eq in self.equipment_data]
        
        ax.scatter(flowrates, pressures, c='#a855f7', s=100, alpha=0.8, edgecolors='white', linewidth=1)
        
        ax.set_xlabel('Flowrate', color='#8892a8')
        ax.set_ylabel('Pressure', color='#8892a8')
        ax.set_title('Pressure vs Flowrate', color='#f0f4ff', fontsize=12, fontweight='bold')
        ax.tick_params(colors='#8892a8')
        ax.spines['bottom'].set_color('#3d4a66')
        ax.spines['left'].set_color('#3d4a66')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(True, alpha=0.2, color='#3d4a66')
        
        self.scatter_canvas.fig.tight_layout()
        self.scatter_canvas.draw()
