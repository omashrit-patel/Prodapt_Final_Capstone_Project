import matplotlib.pyplot as plt
import matplotlib.patches as patches

fig, ax = plt.subplots(figsize=(10, 6))

def draw_box(ax, x, y, width, height, text, color):
    rect = patches.Rectangle((x, y), width, height, linewidth=1, edgecolor='black', facecolor=color, alpha=0.7)
    ax.add_patch(rect)
    ax.text(x + width/2, y + height/2, text, ha='center', va='center', fontsize=10, weight='bold', wrap=True)

# Sources
draw_box(ax, 0, 4, 2, 1, "CSV Landing Zone\n(Telecom Logs)", "#FFCCCC")

# Raw
draw_box(ax, 3, 4, 2, 1, "Raw Data\n(Validated CSV)", "#FFE5CC")

# Processing
draw_box(ax, 6, 4, 2, 1, "PySpark ETL Pipeline\n(Standardize, Aggregate)", "#FFFFCC")

# Processed
draw_box(ax, 9, 4, 2, 1, "Processed Data\n(Parquet Partitioned)", "#CCFFCC")

# Warehouse
draw_box(ax, 6, 2, 2, 1, "Data Warehouse\n(SQLite Star Schema)", "#CCE5FF")

# API
draw_box(ax, 6, 0, 2, 1, "FastAPI Backend\n(REST Endpoints)", "#E5CCFF")

# Frontend
draw_box(ax, 9, 0, 2, 1, "React Dashboard\n(Vite + Chart.js)", "#FFCCFF")

# ML
draw_box(ax, 3, 2, 2, 1, "Machine Learning\n(Random Forest)", "#FFCCCC")

# Arrows
ax.annotate('', xy=(3, 4.5), xytext=(2, 4.5), arrowprops=dict(arrowstyle="->", lw=2))
ax.annotate('', xy=(6, 4.5), xytext=(5, 4.5), arrowprops=dict(arrowstyle="->", lw=2))
ax.annotate('', xy=(9, 4.5), xytext=(8, 4.5), arrowprops=dict(arrowstyle="->", lw=2))
ax.annotate('', xy=(7, 3), xytext=(7, 4), arrowprops=dict(arrowstyle="->", lw=2))
ax.annotate('', xy=(7, 1), xytext=(7, 2), arrowprops=dict(arrowstyle="->", lw=2))
ax.annotate('', xy=(9, 0.5), xytext=(8, 0.5), arrowprops=dict(arrowstyle="->", lw=2))
ax.annotate('', xy=(5, 2.5), xytext=(6, 2.5), arrowprops=dict(arrowstyle="->", lw=2))
ax.annotate('', xy=(5, 2.2), xytext=(6, 0.5), arrowprops=dict(arrowstyle="->", lw=2, connectionstyle="angle,angleA=0,angleB=90,rad=10"))

ax.set_xlim(-1, 12)
ax.set_ylim(-1, 6)
ax.axis('off')
plt.title("Telecom Network Intelligence System - Architecture Diagram", fontsize=14, weight='bold')

plt.tight_layout()
plt.savefig('docs/architecture-diagram.png', dpi=300)
print("Saved docs/architecture-diagram.png")
