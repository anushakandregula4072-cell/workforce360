"""
WorkForce360 — Chart Helper Functions
app/utils/chart_helpers.py

Reusable Plotly chart functions used across all Streamlit pages.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# ── Brand colours ─────────────────────────────────────────────────────────────
RED    = '#e74c3c'
GREEN  = '#2ecc71'
BLUE   = '#3498db'
ORANGE = '#f39c12'
PURPLE = '#9b59b6'
AVG_LINE_COLOR = 'rgba(150,150,150,0.7)'


def attrition_bar(df: pd.DataFrame, col: str, title: str) -> go.Figure:
    """Horizontal bar chart: attrition rate % grouped by `col`."""
    grouped = (
        df.groupby(col)['AttritionBinary']
        .agg(['mean', 'sum', 'count'])
        .reset_index()
    )
    grouped.columns = [col, 'Rate', 'Attritions', 'Total']
    grouped['Rate'] = (grouped['Rate'] * 100).round(2)
    grouped = grouped.sort_values('Rate', ascending=True)

    overall_avg = df['AttritionBinary'].mean() * 100

    fig = px.bar(
        grouped, x='Rate', y=col, orientation='h',
        text=grouped['Rate'].apply(lambda x: f'{x:.1f}%'),
        color='Rate',
        color_continuous_scale=['#2ecc71', '#f39c12', '#e74c3c'],
        title=title,
        labels={'Rate': 'Attrition Rate (%)', col: ''},
    )
    fig.add_vline(
        x=overall_avg, line_dash='dash', line_color=AVG_LINE_COLOR,
        annotation_text=f'Avg {overall_avg:.1f}%',
        annotation_position='top right'
    )
    fig.update_traces(textposition='outside')
    fig.update_layout(
        coloraxis_showscale=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#e0e0e0',
        title_font_size=16,
        margin=dict(l=10, r=30, t=50, b=10),
    )
    return fig


def salary_histogram(df: pd.DataFrame) -> go.Figure:
    """Overlapping income histograms for stayed vs left."""
    fig = go.Figure()
    for label, color, name in [('No', GREEN, 'Stayed'), ('Yes', RED, 'Left')]:
        subset = df[df['Attrition'] == label]['MonthlyIncome']
        fig.add_trace(go.Histogram(
            x=subset, name=name, opacity=0.65,
            marker_color=color, nbinsx=40,
            histnorm='probability density'
        ))
    fig.update_layout(
        barmode='overlay',
        title='Monthly Income Distribution: Stayed vs Left',
        xaxis_title='Monthly Income ($)',
        yaxis_title='Density',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#e0e0e0',
        legend=dict(bgcolor='rgba(0,0,0,0)'),
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


def overtime_bar(df: pd.DataFrame) -> go.Figure:
    """Grouped bar: attrition rate by overtime status."""
    ot = (
        df.groupby(['OverTime', 'Attrition'])
        .size().unstack(fill_value=0)
    )
    ot_pct = ot.div(ot.sum(axis=1), axis=0) * 100
    ot_pct = ot_pct.reset_index()

    fig = px.bar(
        ot_pct, x='OverTime', y='Yes',
        color='OverTime',
        color_discrete_map={'Yes': RED, 'No': GREEN},
        text=ot_pct['Yes'].apply(lambda x: f'{x:.1f}%'),
        title='Attrition Rate by Overtime Status',
        labels={'Yes': 'Attrition Rate (%)', 'OverTime': 'Overtime'},
    )
    fig.update_traces(textposition='outside')
    fig.update_layout(
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#e0e0e0',
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


def age_group_chart(df: pd.DataFrame) -> go.Figure:
    """Dual-axis bar+line: attrition rate and headcount by age group."""
    import numpy as np
    bins   = [18, 25, 35, 45, 55, 65]
    labels = ['18-24', '25-34', '35-44', '45-54', '55+']
    df = df.copy()
    df['AgeGroup'] = pd.cut(df['Age'], bins=bins, labels=labels, right=False)

    age_df = (
        df.groupby('AgeGroup', observed=True)['AttritionBinary']
        .agg(['mean', 'count']).reset_index()
    )
    age_df.columns = ['AgeGroup', 'Rate', 'Count']
    age_df['Rate'] = age_df['Rate'] * 100

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=age_df['AgeGroup'].astype(str), y=age_df['Rate'],
        name='Attrition Rate (%)', marker_color=RED, opacity=0.8,
        yaxis='y1'
    ))
    fig.add_trace(go.Scatter(
        x=age_df['AgeGroup'].astype(str), y=age_df['Count'],
        name='Headcount', line=dict(color=BLUE, width=2),
        mode='lines+markers', yaxis='y2'
    ))
    fig.update_layout(
        title='Attrition Rate & Headcount by Age Group',
        yaxis=dict(title='Attrition Rate (%)', color=RED),
        yaxis2=dict(title='Headcount', overlaying='y', side='right', color=BLUE),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#e0e0e0',
        legend=dict(bgcolor='rgba(0,0,0,0)'),
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


def risk_gauge(probability: float) -> go.Figure:
    """Gauge chart for attrition probability on Churn Predictor page."""
    pct = round(probability * 100, 1)
    if probability >= 0.65:
        color = RED
    elif probability >= 0.35:
        color = ORANGE
    else:
        color = GREEN

    fig = go.Figure(go.Indicator(
        mode='gauge+number+delta',
        value=pct,
        delta={'reference': 16.1, 'suffix': '%', 'relative': False},
        number={'suffix': '%', 'font': {'size': 40, 'color': color}},
        title={'text': 'Attrition Probability', 'font': {'size': 18, 'color': '#e0e0e0'}},
        gauge={
            'axis': {'range': [0, 100], 'tickcolor': '#e0e0e0'},
            'bar':  {'color': color, 'thickness': 0.25},
            'bgcolor': 'rgba(0,0,0,0)',
            'borderwidth': 0,
            'steps': [
                {'range': [0,  35],  'color': 'rgba(46,204,113,0.15)'},
                {'range': [35, 65],  'color': 'rgba(243,156,18,0.15)'},
                {'range': [65, 100], 'color': 'rgba(231,76,60,0.15)'},
            ],
            'threshold': {
                'line': {'color': 'white', 'width': 2},
                'thickness': 0.75,
                'value': 16.1
            }
        }
    ))
    fig.update_layout(
        height=280,
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#e0e0e0',
        margin=dict(l=20, r=20, t=40, b=10),
    )
    return fig
