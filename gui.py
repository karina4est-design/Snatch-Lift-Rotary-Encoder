"""Dashboard Streamlit. Model mekanis: simulasi.py. Sensor: encoder_model.py."""
import math
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

import simulasi as fisika
from encoder_model import simulasi_encoder
from model_fleksibel import simulasi_fleksibel

ROOT = Path(__file__).resolve().parent
SKENARIO = {"S1": (0., 5.), "S2": (.1, 5.), "S3": (.2, 5.),
            "I1": (.1, 2.), "I3": (.1, 8.)}
DT = [.001, .0005, .00025]
MEKANIS = ["t", "theta", "omega", "alpha", "y", "v", "a", "T", "tau_tali", "fase"]
ENCODER = ["t", "theta_model", "theta_encoder", "omega_model", "omega_encoder",
           "alpha_model", "alpha_encoder", "count", "error_theta", "error_omega", "error_alpha"]
NAV = ["System Overview", "Rotational Dynamics", "Rope Monitoring", "Load Motion",
       "Rotary Encoder", "Numerical Verification", "Simulation Data"]

st.set_page_config(page_title="Hoist Dynamics Lab", layout="wide", page_icon="⚙️")
st.markdown("""
<style>
.block-container {max-width: 1450px; padding-top: 2rem;}
[data-testid="stMetric"] {background:#f5f8fc;border:1px solid #dde6f1;
border-radius:12px;padding:14px 16px;}
h1,h2,h3 {letter-spacing:-.025em;}
.hoist-head {background:linear-gradient(115deg,#102a47,#20548a);
padding:23px 26px;border-radius:14px;color:white;margin-bottom:1rem;}
.hoist-head h1 {color:white;margin:0;font-size:2rem;padding:0;}
.hoist-head p {margin:6px 0 0;color:#d9e8f8;}
</style>""", unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def run_model(s0, inertia, dt, physical, mode):
    if mode == "Skenario penelitian":
        return fisika.simulasi(s0, inertia, dt)
    return simulasi_fleksibel(s0, inertia, dt, *physical)

@st.cache_data(show_spinner=False)
def run_encoder(data, tc, ppr, fs):
    return simulasi_encoder(data, tc, ppr, fs)

@st.cache_data(show_spinner=False)
def convergence():
    rows = []
    for name, (slack, inertia) in SKENARIO.items():
        results = [fisika.simulasi(slack, inertia, h)[1] for h in DT]
        ref = results[-1]
        for h, item in zip(DT, results):
            row = {"Skenario": name, "dt (s)": h}
            for key in ["T_max", "alpha_min", "DAF"]:
                row[key] = item[key]
                row["Selisih " + key + " (%)"] = (
                    abs(item[key] - ref[key]) / abs(ref[key]) * 100
                    if ref[key] else float("nan"))
            rows.append(row)
    return pd.DataFrame(rows)

def chart(df, cols, title, unit, events=None, step=False):
    fig = go.Figure()
    colors = ["#1459A6", "#E17B22", "#008777"]
    names = {"theta_model": "Model", "theta_encoder": "Encoder",
             "omega_model": "Model", "omega_encoder": "Encoder",
             "alpha_model": "Model", "alpha_encoder": "Encoder"}
    for index, key in enumerate(cols):
        fig.add_trace(go.Scatter(x=df["t"], y=df[key], name=names.get(key, key),
            mode="lines", line=dict(color=colors[index % len(colors)], width=2,
                                     dash="dash" if index else "solid",
                                     shape="hv" if step else "linear")))
    if events:
        tc, ta = events["t_tegang"], events["t_angkat"]
        fig.add_vline(x=tc, line_dash="dot", line_color="#E17B22",
                      annotation_text="Tali tegang", annotation_position="top left")
        if ta is not None:
            fig.add_vline(x=ta, line_dash="dot", line_color="#008777",
                          annotation_text="Beban terangkat", annotation_position="bottom right")
    fig.update_layout(template="plotly_white", title=title, height=350,
                      xaxis_title="Waktu (s)", yaxis_title=unit,
                      hovermode="x unified", margin=dict(l=45,r=25,t=65,b=50),
                      legend=dict(orientation="h",y=1.03,x=0), showlegend=len(cols)>1)
    st.plotly_chart(fig, use_container_width=True)

def download(df, label, filename):
    st.download_button(label, df.to_csv(index=False).encode("utf-8"), filename,
                       "text/csv", key=filename)

def animation(df, evaluation, slack, span, physical):
    # Sampel visual diambil dari data numerik, bukan persamaan baru.
    cut = df[df.t <= span]
    if cut.empty:
        cut = df.iloc[:1]
    stride = max(1, math.ceil(len(cut) / 150))
    sample = cut.iloc[::stride]
    extra = [cut.iloc[[-1]]]
    for key in ("t_tegang", "t_angkat"):
        t = evaluation[key]
        if t is not None and t <= span:
            extra.append(cut.iloc[[(cut.t-t).abs().argmin()]])
    sample = pd.concat([sample, *extra]).drop_duplicates("t").sort_values("t")
    frames = sample[["t","theta","omega","y","T","fase"]].values.tolist()
    payload = json.dumps({"frames":frames, "slack":slack, "r":physical[1], "mass":physical[0],
                          "mg":physical[0]*physical[5]}, allow_nan=False)
    html = """<!doctype html><html><head><meta charset="utf-8"><style>
    *{box-sizing:border-box}body{font:14px Arial,sans-serif;margin:0;color:#173552}
    .panel{border:1px solid #dbe5ef;border-radius:14px;background:#f5f8fc;padding:14px}
    canvas{width:100%;height:auto;display:block;background:white;border-radius:10px}
    .controls{display:flex;align-items:center;gap:10px;margin-top:12px;flex-wrap:wrap}
    button{border:0;background:#1459a6;color:white;padding:10px 16px;border-radius:7px;cursor:pointer}
    input{flex:1;min-width:120px;accent-color:#1459a6}
    .metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:12px 0}
    .metrics div{background:white;border:1px solid #dbe5ef;border-radius:8px;padding:10px}
    small{color:#506986;display:block;margin-bottom:4px}b{font-size:16px}
    .note{font-size:12px;color:#526b84;margin:7px 0 0}
    </style></head><body><div class="panel">
    <canvas id="c" width="900" height="410" aria-label="Skema animasi motor, encoder, drum dan beban"></canvas>
    <div class="controls"><button id="play">▶ Putar</button><button id="reset">Ulang</button>
    <input id="seek" type="range" min="0" value="0" aria-label="Posisi waktu"><span id="time"></span></div>
    <div class="metrics"><div><small>Fase model</small><b id="phase"></b></div>
    <div><small>Posisi beban</small><b id="y"></b></div><div><small>Tegangan tali</small><b id="T"></b></div>
    <div><small>Kecepatan sudut</small><b id="w"></b></div></div>
    <p class="note">Skema ilustratif, tidak berskala. Gerak drum berdasarkan θ, ketinggian beban berdasarkan y, dan status tali berdasarkan data model. Pemutaran diperlambat untuk mengamati transien.</p>
    </div><script>
    const data=__PAYLOAD__, frames=data.frames, c=document.querySelector('#c'), g=c.getContext('2d');
    const seek=document.querySelector('#seek'), play=document.querySelector('#play');
    seek.max=frames.length-1; let i=0, timer=null;
    const maxY=Math.max(0.2,...frames.map(f=>f[3]));
    function line(x1,y1,x2,y2,color='#526b84',width=2){g.beginPath();g.moveTo(x1,y1);g.lineTo(x2,y2);g.strokeStyle=color;g.lineWidth=width;g.stroke()}
    function circle(x,y,r,fill,stroke='#37516b',width=2){g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fillStyle=fill;g.fill();g.strokeStyle=stroke;g.lineWidth=width;g.stroke()}
    function rect(x,y,w,h,fill,stroke){g.fillStyle=fill;g.fillRect(x,y,w,h);if(stroke){g.strokeStyle=stroke;g.lineWidth=2;g.strokeRect(x,y,w,h)}}
    function label(s,x,y,color='#173552',size=15,align='center'){g.font='600 '+size+'px Arial';g.fillStyle=color;g.textAlign=align;g.fillText(s,x,y)}
    function render(){
      const [t,theta,omega,y,T,phase]=frames[i], ropeLoose=(data.r*theta-y-data.slack < -1e-8 || T<1e-8);
      const loadY=335-(Math.max(0,y)/maxY)*155;
      g.clearRect(0,0,900,410); rect(0,0,900,410,'#ffffff');
      rect(65,35,730,12,'#b7c7d8'); line(70,47,70,375,'#d6e0ea',6);line(790,47,790,375,'#d6e0ea',6);
      rect(135,85,145,78,'#627d96','#37516b');
      for(let k=0;k<9;k++)line(145+k*14,91,145+k*14,157,'#9bb0c4',5);
      rect(280,112,105,18,'#9eafbf','#526b84');
      rect(312,100,32,42,'#237dbe','#124a79'); label('Rotary encoder',328,184,'#1459a6',14);
      line(328,142,328,165,'#1459a6',1);
      label('Motor',200,72); label('Drum hoist',448,70);
      circle(448,121,58,'#d5e0ea');circle(448,121,46,'#91a9bf');
      g.save();g.translate(448,121);g.rotate(theta);
      for(let a=0;a<4;a++){g.rotate(Math.PI/2);line(0,0,40,0,'#37516b',8);}
      g.restore();circle(448,121,11,'#294861');
      for(let n=0;n<5;n++)circle(448,121,51-n*2,'rgba(0,0,0,0)','#607e99',1);
      const ropeColor=ropeLoose?'#c38a26':'#147e70';
      g.beginPath();g.moveTo(506,121);
      if(ropeLoose){g.bezierCurveTo(550,165,470,205,506,loadY-43);g.lineTo(506,loadY);}
      else{g.lineTo(506,loadY);}
      g.strokeStyle=ropeColor;g.lineWidth=4;g.stroke();
      label(ropeLoose?'Tali kendur / T ≈ 0':'Tali menahan beban',650,190,ropeColor,14);
      rect(468,loadY,76,40,'#536f88','#37516b');
      label(Number(data.mass.toPrecision(5))+' kg',506,loadY+25,'white',15);
      rect(72,375,715,8,'#a8b9cb');for(let a=80;a<780;a+=20)line(a,383,a-8,393,'#ccd8e3',1);
      label('Lantai',710,403,'#526b84',12);
      if(y>1e-7){line(575,375,575,loadY+40,'#1459a6',1);line(567,375,583,375,'#1459a6');line(567,loadY+40,583,loadY+40,'#1459a6');label('y = '+y.toFixed(3)+' m',590,(375+loadY+40)/2,'#1459a6',13,'left');}
      document.querySelector('#time').textContent=t.toFixed(3)+' s';
      document.querySelector('#phase').textContent=phase;
      document.querySelector('#y').textContent=y.toFixed(3)+' m';
      document.querySelector('#T').textContent=T.toFixed(1)+' N';
      document.querySelector('#w').textContent=omega.toFixed(2)+' rad/s';
      seek.value=i;
    }
    function stop(){clearInterval(timer);timer=null;play.textContent='▶ Putar';}
    play.onclick=()=>{if(timer){stop();return}if(i>=frames.length-1)i=0;play.textContent='Ⅱ Jeda';timer=setInterval(()=>{if(i>=frames.length-1){stop();return}i++;render()},90)};
    seek.oninput=()=>{stop();i=Number(seek.value);render()};
    document.querySelector('#reset').onclick=()=>{stop();i=0;render()};render();
    </script></body></html>""".replace("__PAYLOAD__", payload)
    components.html(html, height=690, scrolling=False)

# Mode standar reproduksi penelitian; mode eksplorasi memakai parameter bebas.
with st.sidebar:
    st.title("Hoist Dynamics Lab")
    page = st.radio("Navigasi", NAV, label_visibility="collapsed")
    st.divider()
    st.subheader("Pengaturan simulasi")
    mode = st.radio("Mode parameter", ["Skenario penelitian", "Eksplorasi bebas"])
    if mode == "Skenario penelitian":
        selected = st.selectbox("Skenario", list(SKENARIO), index=1)
        s0, inertia = SKENARIO[selected]
        dt, ppr, fs = .001, 1024, 100.
        physical = (fisika.m, fisika.r, fisika.tau_motor, fisika.k, fisika.c, fisika.g, fisika.t_max)
        st.markdown(f"Kelonggaran: **{s0:.2f} m**  \nInersia: **{inertia:.1f} kg·m²**")
        st.caption("dt 0,001 s · 1024 PPR · 100 Hz. Pilih Eksplorasi bebas untuk mengubah angka.")
        with st.expander("Parameter tetap"):
            st.write(f"Massa {fisika.m} kg; radius {fisika.r} m; torsi {fisika.tau_motor} N·m")
            st.write(f"k = {fisika.k} N/m; c = {fisika.c} N·s/m; g = {fisika.g} m/s²")
            st.write(f"Durasi {fisika.t_max} s")
    else:
        selected = "Custom"
        st.caption("Ketik langsung 12 parameter. Hasil eksplorasi bukan hasil verifikasi MATLAB.")
        m = st.number_input("Massa beban (kg)", value=100., format="%.4f")
        r = st.number_input("Jari-jari drum (m)", value=.2, format="%.5f")
        tau = st.number_input("Torsi motor (N·m)", value=250., format="%.4f")
        k = st.number_input("Kekakuan tali (N/m)", value=50000., format="%.3f")
        c = st.number_input("Redaman tali (N·s/m)", value=200., format="%.3f")
        gravity = st.number_input("Gravitasi (m/s²)", value=9.81, format="%.5f")
        s0 = st.number_input("Kelonggaran tali (m)", value=.1, format="%.5f")
        inertia = st.number_input("Momen inersia (kg·m²)", value=5., format="%.5f")
        dt = st.number_input("Langkah waktu (s)", value=.001, format="%.8f", step=.0001)
        duration = st.number_input("Durasi simulasi (s)", value=5., format="%.4f")
        ppr = st.number_input("Resolusi encoder (PPR)", value=1024, step=1)
        fs = st.number_input("Frekuensi sampling (Hz)", value=100., format="%.4f")
        physical = (m, r, tau, k, c, gravity, duration)
        st.caption("Quadrature ×4 dan jendela evaluasi 0,5 s tetap.")
    run = st.button("Jalankan simulasi", type="primary", use_container_width=True)
    st.caption("Model virtual · Euler-Cromer")

request = (selected, s0, inertia, dt, ppr, fs, physical, mode)
if run or "run_result_v2" not in st.session_state:
    try:
        if ppr <= 0 or fs <= 0 or not math.isfinite(fs):
            raise ValueError("PPR dan frekuensi sampling harus positif.")
        if fs * physical[-1] > 200000:
            raise ValueError("Maksimum 200.000 sampel encoder. Kurangi durasi atau frekuensi sampling.")
        with st.spinner("Menghitung model fisika dan encoder..."):
            rows, ev = run_model(s0, inertia, dt, physical, mode)
            enc, err = run_encoder(rows, ev["t_tegang"], ppr, fs)
        st.session_state["run_result_v2"] = (request, rows, ev, enc, err)
    except (RuntimeError, ValueError, OverflowError, ZeroDivisionError) as error:
        st.error(f"Simulasi tidak dapat diselesaikan: {error}")
        st.stop()

params, rows, ev, enc, err = st.session_state["run_result_v2"]
name, slack, inertia_run, h_run, ppr_run, fs_run, physical_run, mode_run = params
duration_run = physical_run[-1]
df = pd.DataFrame(rows, columns=MEKANIS)
de = pd.DataFrame(enc, columns=ENCODER)
errors = pd.DataFrame(err, columns=["Besaran","Satuan","MAE","RMSE","Bias"])
if request != params:
    st.warning("Parameter sidebar telah berubah. Klik Jalankan simulasi untuk menerapkan. Hasil di bawah masih milik run sebelumnya.")

st.markdown('<div class="hoist-head"><h1>Hoist Dynamics Lab</h1>'
            '<p>Simulasi snatch lift dan pengukuran rotary encoder virtual</p></div>',
            unsafe_allow_html=True)
st.caption(f"Hasil aktif: {name} · kelonggaran {slack:.3f} m · I {inertia_run:.2f} kg·m² · dt {h_run:g} s · {ppr_run} PPR · {fs_run} Hz")
if mode_run == "Eksplorasi bebas":
    st.info("Hasil eksplorasi bebas — tidak otomatis terverifikasi MATLAB.")
    if 1/fs_run < h_run:
        st.warning("Interval sampling lebih kecil daripada dt mekanis; nilai antara langkah adalah interpolasi, bukan tambahan resolusi solusi fisika.")
with st.expander("Parameter yang digunakan pada hasil aktif"):
    st.write(dict(zip(["Massa (kg)","Radius (m)","Torsi (N·m)","Kekakuan (N/m)","Redaman (N·s/m)","Gravitasi (m/s²)","Durasi (s)"], physical_run)))
st.title(page)
cols = st.columns(4)
for col,(label,value) in zip(cols,[("Tegangan maksimum",f"{ev['T_max']:.2f} N"),
        ("Omega maksimum (rad/s)",f"{ev['omega_max']:.3f}"),
        ("Alpha minimum (rad/s²)",f"{ev['alpha_min']:.3f}"),("DAF",f"{ev['DAF']:.3f}")]):
    col.metric(label,value)
st.caption(f"Indikator puncak dihitung pada {ev['t_tegang']:.3f}–{ev['t_tegang']+fisika.jendela_transien:.3f} s.")
if df.t.iloc[-1] < duration_run-1e-8:
    st.warning(f"Integrasi berhenti pada t = {df.t.iloc[-1]:.3f} s sesuai batas kontak ulang lantai pada model asli.")

if page == "System Overview":
    st.subheader("Animasi sistem hoist")
    span = st.selectbox("Rentang animasi", sorted(set([min(1., duration_run), duration_run])), format_func=lambda t:f"0–{t:g} s")
    animation(df, ev, slack, span, physical_run)
    st.markdown("**Peristiwa:** tali mulai tegang = "
                f"{ev['t_tegang']:.6f} s; beban terangkat = "
                + (f"{ev['t_angkat']:.6f} s." if ev["t_angkat"] is not None else "belum terangkat."))
    chart(df, ["T"], "Tegangan tali", "N", ev)

elif page == "Rotational Dynamics":
    chart(df, ["theta"], "Posisi sudut drum", "rad", ev)
    chart(df, ["omega"], "Kecepatan sudut drum", "rad/s", ev)
    chart(df, ["alpha"], "Percepatan sudut drum", "rad/s²", ev)
    st.caption("Alpha negatif berarti torsi bersih melawan arah rotasi positif.")

elif page == "Rope Monitoring":
    chart(df, ["T"], "Tegangan tali", "N", ev)
    chart(df, ["tau_tali"], "Torsi akibat tegangan tali", "N·m", ev)
    st.write(f"Waktu kelonggaran awal habis: {ev['t_tegang']:.6f} s.")
    st.latex(r"DAF=\frac{T_{max}}{mg}")
    st.caption("DAF bukan batas keselamatan crane; ini hasil model, bukan uji peralatan.")

elif page == "Load Motion":
    animation(df, ev, slack, duration_run, physical_run)
    for key,title,unit in [("y","Posisi beban","m"),("v","Kecepatan beban","m/s"),("a","Percepatan beban","m/s²")]:
        chart(df, [key], title, unit, ev)

elif page == "Rotary Encoder":
    c1,c2,c3=st.columns(3)
    c1.metric("Count per putaran",f"{ppr_run*4} CPR")
    c2.metric("Resolusi sudut",f"{360/(ppr_run*4):.5f}°")
    c3.metric("Interval sampling",f"{1000/fs_run:.1f} ms")
    st.caption("Encoder incremental virtual, decoding ×4. Posisi dikuantisasi; omega dan alpha diestimasi dari beda hingga.")
    for prefix,title,unit in [("theta","Posisi sudut","rad"),("omega","Kecepatan sudut","rad/s"),("alpha","Percepatan sudut","rad/s²")]:
        chart(de,[prefix+"_model",prefix+"_encoder"],"Model vs encoder — "+title,unit,ev)
    chart(de,["count"],"Count encoder","count",step=True)
    st.subheader("Galat pengukuran dalam jendela transien")
    st.dataframe(errors, use_container_width=True, hide_index=True)
    for key,unit in [("theta","rad"),("omega","rad/s"),("alpha","rad/s²")]:
        chart(de,["error_"+key],"Galat "+key,unit,ev)
    download(de,"Unduh data encoder","hasil_encoder_gui.csv")
    download(errors,"Unduh rekap galat","galat_encoder_gui.csv")

elif page == "Numerical Verification":
    st.info("Verifikasi ini membandingkan hasil numerik, bukan validasi terhadap eksperimen crane nyata.")
    st.subheader("Uji konvergensi — lima skenario standar")
    with st.spinner("Menghitung ulang tiga langkah waktu..."):
        conv=convergence()
    st.dataframe(conv, use_container_width=True,hide_index=True)
    ecols=["Selisih "+k+" (%)" for k in ["T_max","alpha_min","DAF"]]
    maximum=conv[ecols].max().max()
    st.metric("Selisih maksimum terhadap dt 0,00025 s",f"{maximum:.4f}%")
    st.caption("Referensi tiap skenario adalah dt terkecil; ambang 1% adalah target studi, bukan standar industri.")
    if maximum < 1: st.success("Seluruh selisih yang dihitung berada di bawah target 1%.")
    download(conv,"Unduh tabel konvergensi","konvergensi_gui.csv")
    st.divider()
    st.subheader("Pembanding MATLAB ode45")
    st.caption("Data pembanding tersimpan dari tabel hasil MATLAB yang kamu kirim (lima skenario standar, dt Python 0,001 s). Bukan MATLAB yang dijalankan oleh GUI.")
    path=ROOT/"matlab_benchmark.csv"
    if path.exists():
        bench=pd.read_csv(path)
        for name in ["Tmax","Alpha","DAF"]:
            bench["Selisih "+name+" (%)"]=(bench[name+"_python"]-bench[name+"_matlab"]).abs()/bench[name+"_matlab"].abs()*100
        st.dataframe(bench,use_container_width=True,hide_index=True)
        ec=["Selisih "+k+" (%)" for k in ["Tmax","Alpha","DAF"]]
        st.metric("Selisih maksimum Python–MATLAB",f"{bench[ec].max().max():.4f}%")
        fig=px.bar(bench,x="Skenario",y=ec,barmode="group",template="plotly_white",labels={"value":"Selisih (%)","variable":"Besaran"})
        st.plotly_chart(fig,use_container_width=True)
        download(bench,"Unduh rekap pembanding MATLAB","verifikasi_matlab_gui.csv")
    else:
        st.warning("File matlab_benchmark.csv belum tersedia.")
    old=ROOT/"grafik"
    if old.exists():
        images=[p for p in old.iterdir() if p.suffix.lower() in {".png",".jpg",".jpeg"} and any(s in p.stem.lower() for s in ["matlab","validasi","verifikasi"])]
        if images:
            with st.expander("Grafik verifikasi yang telah disimpan"):
                for img in sorted(images): st.image(str(img),caption=img.name)

elif page == "Simulation Data":
    st.subheader("Parameter hasil aktif")
    pd_params = pd.DataFrame([dict(zip(
        ["Skenario","s0","I","dt","PPR","fs","m","r","tau","k","c","g","durasi","mode"],
        [name,slack,inertia_run,h_run,ppr_run,fs_run,*physical_run,mode_run]))])
    st.dataframe(pd_params, use_container_width=True, hide_index=True)
    download(pd_params,"Unduh parameter hasil aktif","parameter_gui.csv")
    st.subheader("Data mekanis")
    st.dataframe(df, use_container_width=True,hide_index=True)
    download(df,"Unduh data mekanis","hasil_simulasi_gui.csv")
    st.subheader("Data encoder")
    st.dataframe(de,use_container_width=True,hide_index=True)
    download(de,"Unduh data sensor","data_sensor_gui.csv")
    st.subheader("Evaluasi galat")
    st.dataframe(errors,use_container_width=True,hide_index=True)
