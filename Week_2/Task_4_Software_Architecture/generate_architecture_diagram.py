"""
Bluestock Fintech - Software Architecture Data Flow Generator
Creates a high-resolution (300 DPI) architectural diagram showing how data flows
from a user action in a web application through the backend and data pipeline
to an analytics dashboard.
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_IMAGE = os.path.join(OUTPUT_DIR, "architecture_diagram.png")

def create_architecture_diagram():
    fig, ax = plt.subplots(figsize=(16, 10), dpi=300)
    fig.patch.set_facecolor('#0F172A') # Dark slate background
    ax.set_facecolor('#0F172A')
    
    # Hide axes
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Header Title
    ax.text(8, 9.4, "BLUESTOCK FINTECH: END-TO-END DATA FLOW ARCHITECTURE", 
            ha='center', va='center', color='#F8FAFC', fontsize=18, fontweight='bold', fontfamily='sans-serif')
    ax.text(8, 8.9, "From User Interaction in Trading Web App to Real-Time BI & Analytics Dashboard", 
            ha='center', va='center', color='#94A3B8', fontsize=12, fontfamily='sans-serif')
    
    # Define 5 major Architectural Layers (x-coords, widths, colors)
    layers = [
        {
            "title": "1. FRONTEND / CLIENT",
            "subtitle": "User Interaction Layer",
            "color": "#3B82F6", # Blue
            "bg_color": "#1E293B",
            "border_color": "#3B82F6",
            "x": 0.8, "y": 1.5, "w": 2.6, "h": 6.8,
            "items": [
                ("User Actions", "• Click 'Buy/Sell' Order\n• View Stock Screener\n• Apply for SME IPO\n• Manage Demat Funds"),
                ("Client Technologies", "• React / Next.js Web\n• Flutter Mobile App\n• Redux / React Query\n• WebSocket Live Ticks")
            ]
        },
        {
            "title": "2. GATEWAY & BACKEND",
            "subtitle": "Business Logic & RMS",
            "color": "#8B5CF6", # Purple
            "bg_color": "#1E293B",
            "border_color": "#8B5CF6",
            "x": 3.8, "y": 1.5, "w": 2.6, "h": 6.8,
            "items": [
                ("API Gateway & Auth", "• Kong / Nginx Gateway\n• JWT / OAuth 2.0 Auth\n• Rate Limiting & SSL\n• Audit Request Logging"),
                ("Microservices", "• Order Management (OMS)\n• Risk Management (RMS)\n• User & Demat Service\n• Exchange Order Routing")
            ]
        },
        {
            "title": "3. TRANSACTIONAL OLTP",
            "subtitle": "ACID Data Storage",
            "color": "#10B981", # Emerald Green
            "bg_color": "#1E293B",
            "border_color": "#10B981",
            "x": 6.8, "y": 1.5, "w": 2.6, "h": 6.8,
            "items": [
                ("Primary Database", "• PostgreSQL 16 (OLTP)\n• Normalized Tables (3NF)\n• Orders, Users, Holdings\n• ACID Transactions"),
                ("In-Memory Cache", "• Redis Cluster 7.0\n• Session Token Store\n• Live Market Quote Depth\n• Sub-millisecond latency")
            ]
        },
        {
            "title": "4. DATA PIPELINE / CDC",
            "subtitle": "Streaming & Batch ETL",
            "color": "#F59E0B", # Amber
            "bg_color": "#1E293B",
            "border_color": "#F59E0B",
            "x": 9.8, "y": 1.5, "w": 2.6, "h": 6.8,
            "items": [
                ("Change Data Capture", "• Debezium Connector\n• PostgreSQL WAL stream\n• Apache Kafka / Event Bus\n• Zero-loss pub/sub"),
                ("Orchestration & ETL", "• Apache Airflow DAGs\n• dbt (Data Build Tool)\n• Data Cleansing & Dedupe\n• Aggregation Pipelines")
            ]
        },
        {
            "title": "5. ANALYTICS & BI",
            "subtitle": "Data Warehouse & Insights",
            "color": "#EC4899", # Pink
            "bg_color": "#1E293B",
            "border_color": "#EC4899",
            "x": 12.8, "y": 1.5, "w": 2.6, "h": 6.8,
            "items": [
                ("OLAP Warehouse", "• Snowflake / ClickHouse\n• Columnar Data Storage\n• Star / Snowflake Schema\n• Fact & Dim Tables"),
                ("Analytics Dashboards", "• Power BI & Tableau\n• Real-Time Metabase\n• Trader Churn Models\n• Revenue & Risk Reports")
            ]
        }
    ]
    
    # Draw Layer Containers
    for l in layers:
        # Outer Card
        rect = patches.FancyBboxPatch(
            (l["x"], l["y"]), l["w"], l["h"],
            boxstyle="round,pad=0.15,rounding_size=0.2",
            facecolor=l["bg_color"], edgecolor=l["border_color"],
            linewidth=2, zorder=2
        )
        ax.add_patch(rect)
        
        # Layer Header
        header_y = l["y"] + l["h"] - 0.45
        ax.text(l["x"] + l["w"]/2, header_y, l["title"],
                ha='center', va='center', color=l["color"], fontsize=11, fontweight='bold', fontfamily='sans-serif', zorder=3)
        ax.text(l["x"] + l["w"]/2, header_y - 0.35, l["subtitle"],
                ha='center', va='center', color='#94A3B8', fontsize=8.5, fontfamily='sans-serif', zorder=3)
        
        # Header divider line
        ax.plot([l["x"] + 0.2, l["x"] + l["w"] - 0.2], [header_y - 0.65, header_y - 0.65],
                color='#334155', linewidth=1.2, zorder=3)
        
        # Inner Box 1
        b1_y = l["y"] + 3.4
        b1_rect = patches.FancyBboxPatch(
            (l["x"] + 0.15, b1_y), l["w"] - 0.3, 2.1,
            boxstyle="round,pad=0.1,rounding_size=0.15",
            facecolor="#0F172A", edgecolor="#334155", linewidth=1.2, zorder=3
        )
        ax.add_patch(b1_rect)
        ax.text(l["x"] + 0.3, b1_y + 1.8, l["items"][0][0], color=l["color"], fontsize=9.5, fontweight='bold', zorder=4)
        ax.text(l["x"] + 0.3, b1_y + 0.9, l["items"][0][1], color='#CBD5E1', fontsize=8, va='center', fontfamily='monospace', zorder=4)
        
        # Inner Box 2
        b2_y = l["y"] + 0.5
        b2_rect = patches.FancyBboxPatch(
            (l["x"] + 0.15, b2_y), l["w"] - 0.3, 2.5,
            boxstyle="round,pad=0.1,rounding_size=0.15",
            facecolor="#0F172A", edgecolor="#334155", linewidth=1.2, zorder=3
        )
        ax.add_patch(b2_rect)
        ax.text(l["x"] + 0.3, b2_y + 2.2, l["items"][1][0], color=l["color"], fontsize=9.5, fontweight='bold', zorder=4)
        ax.text(l["x"] + 0.3, b2_y + 1.1, l["items"][1][1], color='#CBD5E1', fontsize=8, va='center', fontfamily='monospace', zorder=4)

    # Draw Connecting Flow Arrows
    arrow_props = dict(facecolor='#38BDF8', edgecolor='#38BDF8', arrowstyle="->", lw=2.5, mutation_scale=20)
    
    # 1 -> 2 (HTTP / REST)
    ax.annotate("", xy=(3.8, 5.0), xytext=(3.4, 5.0), arrowprops=arrow_props, zorder=5)
    ax.text(3.6, 5.3, "HTTPS / REST\nJSON Payload", ha='center', va='bottom', color='#38BDF8', fontsize=7.5, fontweight='bold')
    
    # 2 -> 3 (SQL / ACID Write)
    ax.annotate("", xy=(6.8, 5.0), xytext=(6.4, 5.0), arrowprops=arrow_props, zorder=5)
    ax.text(6.6, 5.3, "SQL Writes\n(ACID Commits)", ha='center', va='bottom', color='#38BDF8', fontsize=7.5, fontweight='bold')
    
    # 3 -> 4 (CDC / Kafka)
    ax.annotate("", xy=(9.8, 5.0), xytext=(9.4, 5.0), arrowprops=arrow_props, zorder=5)
    ax.text(9.6, 5.3, "CDC Event\nStream (WAL)", ha='center', va='bottom', color='#38BDF8', fontsize=7.5, fontweight='bold')
    
    # 4 -> 5 (ETL / Warehouse Load)
    ax.annotate("", xy=(12.8, 5.0), xytext=(12.4, 5.0), arrowprops=arrow_props, zorder=5)
    ax.text(12.6, 5.3, "Batch / dbt\nAggregations", ha='center', va='bottom', color='#38BDF8', fontsize=7.5, fontweight='bold')
    
    # Bottom Feedback / Monitoring Loop
    back_arrow = dict(facecolor='#64748B', edgecolor='#64748B', arrowstyle="->", lw=1.8, mutation_scale=15, linestyle='--')
    ax.annotate("", xy=(2.1, 1.2), xytext=(14.1, 1.2), arrowprops=back_arrow, zorder=5)
    ax.text(8.0, 0.8, "Continuous Observability & Closed-Loop ML: Automated Risk Nudges, Fraud Alerts & Churn Retargeting",
            ha='center', va='center', color='#94A3B8', fontsize=9, fontstyle='italic')
    
    plt.tight_layout()
    plt.savefig(OUTPUT_IMAGE, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
    plt.close()
    print(f"Architecture diagram successfully saved to: {OUTPUT_IMAGE}")

if __name__ == "__main__":
    create_architecture_diagram()
