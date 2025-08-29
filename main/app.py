import dash
from dash import html, dcc
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.DARKLY])
server = app.server

df = pd.read_csv("data.csv")
total_incidents = len(df)

duration_mapping = {
    "02 min et moins": 1,
    "03 à 04 min": 3.5,
    "05 à 09 min": 7,
    "10 à 14 min": 12,
    "15 à 19 min": 17,
    "20 à 24 min": 22,
    "25 à 29 min": 27,
    "30 min et plus": 35
}

df['duration_numeric'] = df['incident_duration_minutes'].map(duration_mapping)
avg_duration = df['duration_numeric'].mean()

material_damage_pct = (df['material_damage'].sum() / len(df)) * 100

evacuation_count = df[df['evacuation'].notna() & (df['evacuation'] != "#")].shape[0]

evacuation_pct = (evacuation_count / len(df)) * 100

df['incident_time'] = pd.to_datetime(df['incident_time'], errors='coerce')

df['incident_hour'] = df['incident_time'].dt.hour

hours = df['incident_hour'].dropna().astype(int)

peak_hour = hours.value_counts().idxmax()
peak_count = hours.value_counts().max()

peak_hour_label = f"{peak_hour:02d}:00"


most_common_line = df['line'].value_counts().index[0] if len(df) > 0 else "N/A"
df['calendar_day'] = pd.to_datetime(df['calendar_day'])
df['month_start'] = df['calendar_day'].dt.to_period('M').dt.start_time
df_grouped = df.groupby('month_start').size().reset_index()
df_grouped.columns = ['date', 'incident_count']
x_title = "Month"

df_grouped = df_grouped.sort_values('date')

fig = px.line(
    df_grouped,
    x='date',
    y='incident_count',
    
)
fig.update_traces(line=dict(width=4, color="#FF4C00"))
fig.update_layout(
    title=dict(text="<b>INCIDENTS OVER TIME</b>", font=dict(color="#d9f1ff", size=18),x=0.5,
        xanchor="center",),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#d9f1ff", ),
        xaxis=dict(showgrid=False, zeroline=False, tickfont=dict(size=16), linecolor="#9cc7d6", showline=True, color="#9cc7d6"),
        yaxis=dict(showgrid=False, zeroline=False, ticks="", tickfont=dict(size=16), linecolor="#9cc7d6", showline=True, color="#9cc7d6"),
        margin=dict(l=24, r=24, t=40, b=24), xaxis_title=None,
           yaxis_title=None,
)

cause_counts = df.groupby('primary_cause').size().reset_index(name='count')
cause_counts = cause_counts.sort_values('count', ascending=False)
import plotly.express as px

fig_bar = px.bar(
    cause_counts,
    x='count',
    y='primary_cause',
    orientation="h",  
    
)


fig_bar.update_traces(
    marker=dict(color="#FF4C00"),
    hovertemplate="<b>%{y}</b>: %{x}<extra></extra>",
    showlegend=False
)


fig_bar.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=110, r=24, t=36, b=24),
        font=dict(color="#d9f1ff"),
        xaxis=dict(
            tickfont=dict(size=16),
            showgrid=False,
            zeroline=False,
            showline=False,
            ticks="",
            color="#9cc7d6"
        ),
        yaxis=dict( tickfont=dict(size=16),
            showgrid=False,
            zeroline=False,
            showline=False,
            ticks="",
            color="#FF4C00"
        ), xaxis_title=None,
           yaxis_title=None,
        
        bargap=0.3,
        title=dict(
                text="<b>INCIDENTS BY TYPE</b>",
                x=0.5,                 
                xanchor="center",      
                font=dict(color="#d9f1ff", size=18, )
            )
)


cause_counts_primary = df['primary_cause'].value_counts()

max_cause = cause_counts_primary.idxmax()   
max_value = cause_counts_primary.max() 
second_cause = cause_counts_primary.index[1]
second_value = cause_counts_primary.iloc[1]


line_avg_recovery = df.groupby("line")["duration_numeric"].mean()

longest_line = line_avg_recovery.idxmax()
longest_recovery = line_avg_recovery.max()

df['incident_time'] = pd.to_datetime(df['incident_time'], errors='coerce')


df['day_of_week'] = df['calendar_day'].dt.dayofweek
df['hour'] = df['incident_time'].dt.hour


weekday_counts = df[df['day_of_week'] < 5].shape[0]
weekend_counts = df[df['day_of_week'] >= 5].shape[0]


rush_hours = df[(df['hour'].between(7, 9)) | (df['hour'].between(16, 19))]
rush_count = rush_hours.shape[0]
total_count = df.shape[0]

weekday_pct = weekday_counts / total_count * 100
rush_pct = rush_count / total_count * 100

TOTAL = "579"
AVG = "7 min"
TRAIN = "5%"

#adjust position
LINE_BOX = dict(left="55%", top="69%", width="30%", height="30%")   
BAR_BOX  = dict(left="10%", top="69%", width="30%", height="30%")   

POS = {
    "left":  {"left": "20%", "top": "22%"},
    "mid":   {"left": "40%", "top": "22%"},
    "mid-2":   {"left": "60%", "top": "22%"},
    "right": {"left": "80%", "top": "22%"},
}

def kpi_card(label_top=None, value="", label_bottom=None):
    return dbc.Card(
        dbc.CardBody([
            html.Div(label_top or "", className="kpi-label") if label_top else None,
            html.Div(value, className="kpi-value"),
            html.Div(label_bottom or "", className="kpi-label") if label_bottom else None,
        ])
    )

bottom_band = html.Div(className="bottom-band", children=[

    html.Div(className="train-wrap", children=[
        html.Img(src="/assets/trains.png", className="train-img")
    ]),

    html.Div(className="facts-box", children=[
        html.Div(className="facts-title", children="Key Facts"),
        html.Div(className="fact", children=[html.Div(className="dot orange"), html.Div(f"Most incidents involve {second_cause} outside other" )]),
        html.Div(className="fact", children=[html.Div(className="dot yellow"), html.Div(f"Peak delays cluster during weekday rush hours.")]),
        html.Div(className="fact", children=[html.Div(className="dot cyan"),   html.Div(f"{longest_line} shows longest average recovery {longest_recovery:.2f} minutes.")]),
        html.Div(className="fact", children=[html.Div(className="dot red"),    html.Div("Few cases require evacuation / emergency.")]),
    ]),
])


app.layout = html.Div(className="page", children=[
    html.Div(className="hero", children=[
        html.Div("MONTREAL METRO INCIDENTS", className="hero-title"),

        html.Div(className="kpi", style=POS["left"],
                 children=kpi_card(value=total_incidents, label_bottom="TOTAL INCIDENTS")),
        html.Div(className="kpi", style=POS["mid"],
                 children=kpi_card(label_bottom="AVG DURATION (Min)", value=round(avg_duration,2))),
        html.Div(className="kpi", style=POS["mid-2"],
                 children=kpi_card(value=peak_hour_label, label_bottom="PEAK HOUR")),
        html.Div(className="kpi", style=POS["right"],
                 children=kpi_card(value=f'{round(evacuation_pct,2)}%', label_bottom="EVACUATION RATE")),

        html.Div(className="panel", style=LINE_BOX, children=[
            dcc.Graph(
                figure=fig,
                config={"displayModeBar": False},
                style={"height": "100%", "width": "100%"}
            )
        ]),

        html.Div(className="panel", style=BAR_BOX, children=[
            dcc.Graph(
                figure=fig_bar,
                config={"displayModeBar": False},
                style={"height": "100%", "width": "100%"}
            )
        ])
    ]),
    bottom_band
])


if __name__ == "__main__":
    app.run(debug=True)
