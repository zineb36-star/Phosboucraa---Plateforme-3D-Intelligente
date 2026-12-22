import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from sklearn.linear_model import LinearRegression

st.set_page_config(page_title="Phosboucraa 3D - Gestion", layout="wide")
st.title("⚡ Phosboucraa - Plateforme 3D Intelligente")

if 'df' not in st.session_state:
    st.session_state.df = pd.DataFrame({
        "ID": [1,2,3,4],
        "Éolienne": ["EO-101", "EO-102", "EO-103", "EO-104"],
        "Production_kW": [450, 380, 500, 320],
        "Vent_m_s": [12, 8, 15, 7],
        "État": ["Marche", "Panne", "Marche", "Maintenance"],
    })

menu = st.sidebar.selectbox("Menu", ["Dashboard 3D", "CRUD - Gestion", "Prévision IA"])

if menu == "Dashboard 3D":
    st.subheader("🌪️ Parc Éolien 3D - Auto Rotation")
    
    mode = st.radio("Mode", ["▶️ Auto Play (kay-dor raso)", "🎮 Manuel"], horizontal=True)
    
    fig3d = go.Figure()
    colors = {"Marche": "green", "Panne": "red", "Maintenance": "orange"}

    if mode.startswith("▶️"):
        # N-saybo 36 frame باش يدور
        frames = []
        for angle in range(0, 360, 10):
            data_frame = []
            for i, row in st.session_state.df.iterrows():
                x0 = i*6
                data_frame.append(go.Scatter3d(x=[x0,x0], y=[0,0], z=[0,10], mode='lines', line=dict(color='gray', width=12)))
                for k in range(3):
                    theta = np.radians(angle + k*120)
                    x1 = x0 + 2.5*np.cos(theta)
                    y1 = 2.5*np.sin(theta)
                    data_frame.append(go.Scatter3d(x=[x0,x1], y=[0,y1], z=[10,10], mode='lines', line=dict(color=colors[row['État']], width=10)))
            frames.append(go.Frame(data=data_frame))

        # Awal frame
        fig3d.add_traces(frames[0].data)
        fig3d.frames = frames

        fig3d.update_layout(
            updatemenus=[dict(type="buttons", showactive=False,
                buttons=[
                    dict(label="▶️ Play", method="animate", args=[None, {"frame": {"duration": 60, "redraw": True}, "fromcurrent": True}]),
                    dict(label="⏸️ Pause", method="animate", args=[[None], {"frame": {"duration": 0, "redraw": False}}])
                ])],
            scene=dict(zaxis=dict(range=[0,12])), height=650
        )
        st.success("Wrek 3la ▶️ Play fo9 l-graph باش t-choufha kat-dor!")
    else:
        angle = st.slider("Harrek rih", 0, 360, 0)
        for i, row in st.session_state.df.iterrows():
            x0 = i*6
            fig3d.add_trace(go.Scatter3d(x=[x0,x0], y=[0,0], z=[0,10], mode='lines', line=dict(color='gray', width=12), name=row['Éolienne']))
            for k in range(3):
                theta = np.radians(angle + k*120)
                x1 = x0 + 2.5*np.cos(theta)
                y1 = 2.5*np.sin(theta)
                fig3d.add_trace(go.Scatter3d(x=[x0,x1], y=[0,y1], z=[10,10], mode='lines', line=dict(color=colors[row['État']], width=8), showlegend=False))

    st.plotly_chart(fig3d, use_container_width=True)
    st.plotly_chart(px.bar(st.session_state.df, x="Éolienne", y="Production_kW", color="État"), use_container_width=True)

elif menu == "CRUD - Gestion":
    st.subheader("📦 CRUD")
    tab1, tab2, tab3, tab4 = st.tabs(["CREATE", "READ", "UPDATE", "DELETE"])
    with tab1:
        with st.form("create"):
            nom = st.text_input("Nom"); prod = st.number_input("Prod", 100, 1000, 400); vent = st.number_input("Vent", 1, 25, 10); etat = st.selectbox("État", ["Marche", "Panne", "Maintenance"])
            if st.form_submit_button("Ajouter"):
                new_row = pd.DataFrame([[st.session_state.df["ID"].max()+1, nom, prod, vent, etat]], columns=st.session_state.df.columns)
                st.session_state.df = pd.concat([st.session_state.df, new_row], ignore_index=True); st.success("Tzadet!")
    with tab2:
        st.dataframe(st.session_state.df, use_container_width=True)
    with tab3:
        id_up = st.selectbox("ID", st.session_state.df["ID"]); new_prod = st.number_input("Prod jdida", 100, 1000, 400)
        if st.button("Modifier"): st.session_state.df.loc[st.session_state.df["ID"]==id_up, "Production_kW"] = new_prod; st.success("T-badlat!")
    with tab4:
        id_del = st.selectbox("ID li t-msa7", st.session_state.df["ID"], key="del")
        if st.button("Supprimer"): st.session_state.df = st.session_state.df[st.session_state.df["ID"]!=id_del]; st.warning("T-msa7!")
else:
    st.subheader("🤖 IA - Prévision")
    X = st.session_state.df[["Vent_m_s"]]; y = st.session_state.df["Production_kW"]; model = LinearRegression().fit(X, y)
    v = st.slider("Vitesse rih", 1, 25, 12); pred = model.predict([[v]])[0]; st.metric("Production", f"{pred:.0f} kW")
    fig = px.scatter(st.session_state.df, x="Vent_m_s", y="Production_kW", color="État", title="Vent vs Production")
    x_line = np.linspace(st.session_state.df["Vent_m_s"].min(), st.session_state.df["Vent_m_s"].max(), 100)
    y_line = model.predict(x_line.reshape(-1,1))
    fig.add_trace(go.Scatter(x=x_line, y=y_line, mode='lines', name='IA', line=dict(color='red', dash='dash')))
    st.plotly_chart(fig, use_container_width=True)