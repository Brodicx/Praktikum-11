"""
Aplikasi Web Streamlit untuk TUGAS AKHIR 10 (TA-10)
Simulasi Sistem Kaku (Stiff ODEs) & Analisis Kestabilan Numerik
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
import time
import pandas as pd
import warnings
warnings.filterwarnings('ignore')

# Konfigurasi halaman
st.set_page_config(
    page_title="TA-10: Simulasi Sistem Kaku",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS untuk styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #ff7f0e;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f0f2f6;
        border-left: 5px solid #1f77b4;
        margin: 1rem 0;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        margin: 1rem 0;
    }
    .warning-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        margin: 1rem 0;
    }
    .error-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f8d7da;
        border-left: 5px solid #dc3545;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# FUNGSI-FUNGSI UTAMA
# ============================================================================

def van_der_pol_system(t, y, mu=1000):
    """
    Sistem persamaan diferensial Van der Pol
    
    Parameters:
    -----------
    t : float
        Waktu
    y : array-like
        [x, y] - state vector
    mu : float
        Parameter kekakuan
    
    Returns:
    --------
    dydt : array
        Turunan [dx/dt, dy/dt]
    """
    x, y_val = y[0], y[1]
    
    dxdt = y_val
    dydt = mu * (1 - x**2) * y_val - x
    
    return np.array([dxdt, dydt])


def euler_explicit(f, t_span, y0, h, args=()):
    """Metode Euler Eksplisit"""
    t_start, t_end = t_span
    t = np.arange(t_start, t_end + h, h)
    n = len(t)
    
    y = np.zeros((n, len(y0)))
    y[0] = y0
    
    for i in range(n - 1):
        y[i+1] = y[i] + h * f(t[i], y[i], *args)
        
        if np.any(np.isnan(y[i+1])) or np.any(np.isinf(y[i+1])):
            return t[:i+2], y[:i+2]
    
    return t, y


def rk4_explicit(f, t_span, y0, h, args=()):
    """Metode Runge-Kutta Orde 4 (RK4) Eksplisit"""
    t_start, t_end = t_span
    t = np.arange(t_start, t_end + h, h)
    n = len(t)
    
    y = np.zeros((n, len(y0)))
    y[0] = y0
    
    for i in range(n - 1):
        k1 = f(t[i], y[i], *args)
        k2 = f(t[i] + h/2, y[i] + h*k1/2, *args)
        k3 = f(t[i] + h/2, y[i] + h*k2/2, *args)
        k4 = f(t[i] + h, y[i] + h*k3, *args)
        
        y[i+1] = y[i] + (h/6) * (k1 + 2*k2 + 2*k3 + k4)
        
        if np.any(np.isnan(y[i+1])) or np.any(np.isinf(y[i+1])):
            return t[:i+2], y[:i+2]
    
    return t, y


# ============================================================================
# HEADER DAN SIDEBAR
# ============================================================================

st.markdown('<div class="main-header">📊 TUGAS AKHIR 10 (TA-10)</div>', unsafe_allow_html=True)
st.markdown('<h2 style="text-align: center; color: #666;">Simulasi Sistem Kaku (Stiff ODEs) & Analisis Kestabilan Numerik</h2>', unsafe_allow_html=True)

# Sidebar untuk input parameter
st.sidebar.header("⚙️ Parameter Simulasi")

mu = st.sidebar.slider(
    "Parameter μ (Kekakuan)",
    min_value=1,
    max_value=2000,
    value=1000,
    step=10,
    help="Nilai μ yang lebih besar membuat sistem lebih kaku"
)

x0 = st.sidebar.number_input(
    "Kondisi Awal x(0)",
    min_value=-5.0,
    max_value=5.0,
    value=2.0,
    step=0.1
)

y0_init = st.sidebar.number_input(
    "Kondisi Awal y(0)",
    min_value=-5.0,
    max_value=5.0,
    value=0.0,
    step=0.1
)

t_start = st.sidebar.number_input(
    "Waktu Awal (t_start)",
    min_value=0.0,
    max_value=20.0,
    value=0.0,
    step=0.5
)

t_end = st.sidebar.number_input(
    "Waktu Akhir (t_end)",
    min_value=1.0,
    max_value=50.0,
    value=10.0,
    step=0.5
)

h_euler = st.sidebar.number_input(
    "Step Size untuk Euler (h)",
    min_value=0.0001,
    max_value=0.1,
    value=0.01,
    step=0.001,
    format="%.4f",
    help="Step size untuk metode Euler dan RK4"
)

# Pilihan metode yang akan diuji
st.sidebar.header("🔬 Metode yang Akan Diuji")
test_euler = st.sidebar.checkbox("Euler Eksplisit", value=True)
test_rk4 = st.sidebar.checkbox("RK4 Eksplisit", value=True)
test_rk45 = st.sidebar.checkbox("RK45 (Adaptif)", value=True)
test_radau = st.sidebar.checkbox("Radau (Stiff Solver)", value=True)
test_bdf = st.sidebar.checkbox("BDF (Stiff Solver)", value=True)

# Toleransi untuk scipy solvers
st.sidebar.header("📐 Toleransi")
rtol = st.sidebar.number_input(
    "Relative Tolerance (rtol)",
    min_value=1e-10,
    max_value=1e-3,
    value=1e-6,
    format="%.0e"
)

atol = st.sidebar.number_input(
    "Absolute Tolerance (atol)",
    min_value=1e-10,
    max_value=1e-3,
    value=1e-8,
    format="%.0e"
)

# ============================================================================
# INFORMASI SISTEM
# ============================================================================

st.markdown("---")
st.markdown('<div class="info-box">', unsafe_allow_html=True)
st.markdown("### 📖 Studi Kasus: Osilator Van der Pol")
stiffness_text = "Sangat kaku" if mu >= 1000 else "Tidak kaku" if mu < 10 else "Kaku"
st.markdown(f"""
**Persamaan Van der Pol:**
$$\\frac{{d^2x}}{{dt^2}} - \\mu(1-x^2)\\frac{{dx}}{{dt}} + x = 0$$

**Dalam bentuk sistem ODE:**
$$\\begin{{cases}}
\\frac{{dx}}{{dt}} = y \\\\
\\frac{{dy}}{{dt}} = \\mu(1-x^2)y - x
\\end{{cases}}$$

**Parameter saat ini:**
- μ = {mu:.0f} ({stiffness_text})
- Kondisi awal: x(0) = {x0:.1f}, y(0) = {y0_init:.1f}
- Interval waktu: [{t_start:.1f}, {t_end:.1f}]
""")
st.markdown('</div>', unsafe_allow_html=True)

# ============================================================================
# EKSEKUSI SIMULASI
# ============================================================================

if st.button("🚀 Jalankan Simulasi", type="primary", use_container_width=True):
    
    # Validasi: minimal pilih 1 metode
    if not (test_euler or test_rk4 or test_rk45 or test_radau or test_bdf):
        st.error("⚠️ Pilih minimal 1 metode untuk diuji!")
        st.stop()
    
    y0 = [x0, y0_init]
    t_span = (t_start, t_end)
    
    results = {}
    methods_data = []
    
    # Progress bar
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # ========================================================================
    # 1. METODE EULER
    # ========================================================================
    if test_euler:
        status_text.text("Menjalankan metode Euler Eksplisit...")
        progress_bar.progress(10)
        
        start_time = time.time()
        t_euler, y_euler = euler_explicit(van_der_pol_system, t_span, y0, h_euler, args=(mu,))
        time_euler = time.time() - start_time
        
        has_nan = np.any(np.isnan(y_euler))
        has_inf = np.any(np.isinf(y_euler))
        max_val = np.max(np.abs(y_euler)) if not (has_nan or has_inf) else np.inf
        
        euler_status = 'Gagal (NaN/Inf)' if has_nan or has_inf else ('Gagal (Tidak Stabil)' if max_val > 1e10 else 'Berhasil')
        
        results['euler'] = {
            't': t_euler,
            'y': y_euler,
            'time': time_euler,
            'status': euler_status,
            'nfev': len(t_euler),
            'nsteps': len(t_euler)
        }
        
        methods_data.append({
            'Metode': 'Euler Eksplisit',
            'Waktu Komputasi (s)': f'{time_euler:.4f}',
            'Jumlah Langkah': len(t_euler),
            'Jumlah Evaluasi Fungsi (nfev)': len(t_euler),
            'Status': euler_status
        })
    
    # ========================================================================
    # 2. METODE RK4
    # ========================================================================
    if test_rk4:
        status_text.text("Menjalankan metode RK4 Eksplisit...")
        progress_bar.progress(30)
        
        start_time = time.time()
        t_rk4, y_rk4 = rk4_explicit(van_der_pol_system, t_span, y0, h_euler, args=(mu,))
        time_rk4 = time.time() - start_time
        
        has_nan = np.any(np.isnan(y_rk4))
        has_inf = np.any(np.isinf(y_rk4))
        max_val = np.max(np.abs(y_rk4)) if not (has_nan or has_inf) else np.inf
        
        rk4_status = 'Gagal (NaN/Inf)' if has_nan or has_inf else ('Gagal (Tidak Stabil)' if max_val > 1e10 else 'Berhasil')
        
        results['rk4'] = {
            't': t_rk4,
            'y': y_rk4,
            'time': time_rk4,
            'status': rk4_status,
            'nfev': 4 * len(t_rk4),
            'nsteps': len(t_rk4)
        }
        
        methods_data.append({
            'Metode': 'RK4 Eksplisit',
            'Waktu Komputasi (s)': f'{time_rk4:.4f}',
            'Jumlah Langkah': len(t_rk4),
            'Jumlah Evaluasi Fungsi (nfev)': 4 * len(t_rk4),
            'Status': rk4_status
        })
    
    # ========================================================================
    # 3. METODE RK45
    # ========================================================================
    if test_rk45:
        status_text.text("Menjalankan metode RK45 (Adaptif)...")
        progress_bar.progress(50)
        
        start_time = time.time()
        sol_rk45 = solve_ivp(van_der_pol_system, t_span, y0, method='RK45', 
                            args=(mu,), rtol=rtol, atol=atol)
        time_rk45 = time.time() - start_time
        
        rk45_status = 'Berhasil' if sol_rk45.success else 'Gagal'
        
        results['rk45'] = {
            't': sol_rk45.t,
            'y': sol_rk45.y.T,
            'time': time_rk45,
            'status': rk45_status,
            'nfev': sol_rk45.nfev,
            'nsteps': len(sol_rk45.t),
            'success': sol_rk45.success
        }
        
        methods_data.append({
            'Metode': 'RK45 (Adaptif)',
            'Waktu Komputasi (s)': f'{time_rk45:.4f}',
            'Jumlah Langkah': len(sol_rk45.t),
            'Jumlah Evaluasi Fungsi (nfev)': sol_rk45.nfev,
            'Status': rk45_status
        })
    
    # ========================================================================
    # 4. METODE RADAU
    # ========================================================================
    if test_radau:
        status_text.text("Menjalankan metode Radau (Stiff Solver)...")
        progress_bar.progress(70)
        
        start_time = time.time()
        sol_radau = solve_ivp(van_der_pol_system, t_span, y0, method='Radau', 
                             args=(mu,), rtol=rtol, atol=atol)
        time_radau = time.time() - start_time
        
        radau_status = 'Berhasil' if sol_radau.success else 'Gagal'
        
        results['radau'] = {
            't': sol_radau.t,
            'y': sol_radau.y.T,
            'time': time_radau,
            'status': radau_status,
            'nfev': sol_radau.nfev,
            'nsteps': len(sol_radau.t),
            'success': sol_radau.success
        }
        
        methods_data.append({
            'Metode': 'Radau (Stiff)',
            'Waktu Komputasi (s)': f'{time_radau:.4f}',
            'Jumlah Langkah': len(sol_radau.t),
            'Jumlah Evaluasi Fungsi (nfev)': sol_radau.nfev,
            'Status': radau_status
        })
    
    # ========================================================================
    # 5. METODE BDF
    # ========================================================================
    if test_bdf:
        status_text.text("Menjalankan metode BDF (Stiff Solver)...")
        progress_bar.progress(90)
        
        start_time = time.time()
        sol_bdf = solve_ivp(van_der_pol_system, t_span, y0, method='BDF', 
                           args=(mu,), rtol=rtol, atol=atol)
        time_bdf = time.time() - start_time
        
        bdf_status = 'Berhasil' if sol_bdf.success else 'Gagal'
        
        results['bdf'] = {
            't': sol_bdf.t,
            'y': sol_bdf.y.T,
            'time': time_bdf,
            'status': bdf_status,
            'nfev': sol_bdf.nfev,
            'nsteps': len(sol_bdf.t),
            'success': sol_bdf.success
        }
        
        methods_data.append({
            'Metode': 'BDF (Stiff)',
            'Waktu Komputasi (s)': f'{time_bdf:.4f}',
            'Jumlah Langkah': len(sol_bdf.t),
            'Jumlah Evaluasi Fungsi (nfev)': sol_bdf.nfev,
            'Status': bdf_status
        })
    
    progress_bar.progress(100)
    status_text.text("Simulasi selesai!")
    time.sleep(0.5)
    progress_bar.empty()
    status_text.empty()
    
    # ========================================================================
    # TABEL KINERJA
    # ========================================================================
    st.markdown("---")
    st.markdown('<div class="sub-header">📊 Tabel Kinerja Perbandingan Metode</div>', unsafe_allow_html=True)
    
    if methods_data:
        df_performance = pd.DataFrame(methods_data)
        
        # Tampilkan tabel dengan styling
        st.dataframe(
            df_performance.style.apply(
                lambda row: ['background-color: #d4edda' if 'Berhasil' in str(row['Status']) 
                            else 'background-color: #f8d7da' for _ in row],
                axis=1
            ),
            use_container_width=True,
            hide_index=True
        )
        
        # Download button untuk tabel
        csv = df_performance.to_csv(index=False)
        st.download_button(
            label="📥 Download Tabel Kinerja (CSV)",
            data=csv,
            file_name=f"tabel_kinerja_mu_{mu}.csv",
            mime="text/csv"
        )
    
    # ========================================================================
    # VISUALISASI
    # ========================================================================
    st.markdown("---")
    st.markdown('<div class="sub-header">📈 Visualisasi Hasil</div>', unsafe_allow_html=True)
    
    if not results:
        st.warning("⚠️ Tidak ada hasil untuk divisualisasikan. Pastikan minimal 1 metode dipilih dan berhasil dijalankan.")
    else:
        # Tab untuk berbagai visualisasi
        tab1, tab2, tab3, tab4 = st.tabs(["📉 Solusi x(t) dan y(t)", "🔄 Phase Portrait", "📊 Perbandingan Efisiensi", "📏 Adaptive Step Size"])
        
        with tab1:
            fig, axes = plt.subplots(2, 1, figsize=(12, 10))
            
            # Plot x(t)
            ax1 = axes[0]
            colors = {'euler': 'r', 'rk4': 'b', 'rk45': 'orange', 'radau': 'g', 'bdf': 'purple'}
            labels = {'euler': 'Euler', 'rk4': 'RK4', 'rk45': 'RK45', 'radau': 'Radau', 'bdf': 'BDF'}
            
            for method_key in results.keys():
                if method_key in ['euler', 'rk4']:
                    # Plot hanya jika tidak meledak terlalu cepat
                    if len(results[method_key]['t']) > 10:
                        ax1.plot(results[method_key]['t'][:100], 
                                results[method_key]['y'][:100, 0],
                                color=colors.get(method_key, 'gray'),
                                linestyle='--' if 'Gagal' in results[method_key]['status'] else '-',
                                linewidth=2,
                                label=f"{labels[method_key]} - {results[method_key]['status']}",
                                alpha=0.7)
                else:
                    ax1.plot(results[method_key]['t'], 
                            results[method_key]['y'][:, 0],
                            color=colors.get(method_key, 'gray'),
                            linewidth=2,
                            label=f"{labels[method_key]} - {results[method_key]['status']}")
            
            ax1.set_xlabel('Waktu (t)', fontsize=12)
            ax1.set_ylabel('x(t)', fontsize=12)
            ax1.set_title('Perbandingan Solusi x(t)', fontsize=14, fontweight='bold')
            ax1.grid(True, alpha=0.3)
            ax1.legend()
            
            # Plot y(t)
            ax2 = axes[1]
            for method_key in results.keys():
                if method_key in ['euler', 'rk4']:
                    if len(results[method_key]['t']) > 10:
                        ax2.plot(results[method_key]['t'][:100], 
                                results[method_key]['y'][:100, 1],
                                color=colors.get(method_key, 'gray'),
                                linestyle='--' if 'Gagal' in results[method_key]['status'] else '-',
                                linewidth=2,
                                label=f"{labels[method_key]} - {results[method_key]['status']}",
                                alpha=0.7)
                else:
                    ax2.plot(results[method_key]['t'], 
                            results[method_key]['y'][:, 1],
                            color=colors.get(method_key, 'gray'),
                            linewidth=2,
                            label=f"{labels[method_key]} - {results[method_key]['status']}")
            
            ax2.set_xlabel('Waktu (t)', fontsize=12)
            ax2.set_ylabel('y(t)', fontsize=12)
            ax2.set_title('Perbandingan Solusi y(t)', fontsize=14, fontweight='bold')
            ax2.grid(True, alpha=0.3)
            ax2.legend()
            
            plt.tight_layout()
            st.pyplot(fig)
        
        with tab2:
            fig, ax = plt.subplots(figsize=(10, 8))
            
            for method_key in results.keys():
                if method_key in ['euler', 'rk4']:
                    if len(results[method_key]['t']) > 10:
                        ax.plot(results[method_key]['y'][:100, 0], 
                               results[method_key]['y'][:100, 1],
                               color=colors.get(method_key, 'gray'),
                               linestyle='--',
                               linewidth=2,
                               marker='o',
                               markersize=3,
                               label=f"{labels[method_key]} - {results[method_key]['status']}",
                               alpha=0.7)
                else:
                    ax.plot(results[method_key]['y'][:, 0], 
                           results[method_key]['y'][:, 1],
                           color=colors.get(method_key, 'gray'),
                           linewidth=2,
                           label=f"{labels[method_key]} - {results[method_key]['status']}")
            
            # Tandai kondisi awal
            ax.plot(x0, y0_init, 'ko', markersize=12, label='Kondisi Awal', zorder=5)
            
            ax.set_xlabel('x', fontsize=12)
            ax.set_ylabel('y', fontsize=12)
            ax.set_title('Phase Portrait (x vs y)', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend()
            ax.axis('equal')
            
            plt.tight_layout()
            st.pyplot(fig)
        
        with tab3:
            fig, axes = plt.subplots(1, 2, figsize=(14, 5))
            
            # Bar chart nfev
            ax1 = axes[0]
            methods_list = []
            nfev_list = []
            time_list = []
            color_list = []
            
            for method_key in results.keys():
                methods_list.append(labels[method_key])
                nfev_list.append(results[method_key]['nfev'])
                time_list.append(results[method_key]['time'])
                if 'Gagal' in results[method_key]['status']:
                    color_list.append('#FF6B6B')
                elif method_key in ['rk45']:
                    color_list.append('#FFA500')
                else:
                    color_list.append('#4ECDC4')
            
            bars1 = ax1.bar(methods_list, nfev_list, color=color_list, alpha=0.7, edgecolor='black', linewidth=1.5)
            for bar, val in zip(bars1, nfev_list):
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height,
                        f'{int(val):,}',
                        ha='center', va='bottom', fontsize=10, fontweight='bold')
            
            ax1.set_ylabel('Jumlah Evaluasi Fungsi (nfev)', fontsize=12)
            ax1.set_title('Perbandingan Jumlah Evaluasi Fungsi', fontsize=14, fontweight='bold')
            ax1.set_yscale('log')
            ax1.grid(True, alpha=0.3, axis='y')
            
            # Bar chart waktu
            ax2 = axes[1]
            bars2 = ax2.bar(methods_list, time_list, color=color_list, alpha=0.7, edgecolor='black', linewidth=1.5)
            for bar, val in zip(bars2, time_list):
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'{val:.4f}s',
                        ha='center', va='bottom', fontsize=10, fontweight='bold')
            
            ax2.set_ylabel('Waktu Komputasi (detik)', fontsize=12)
            ax2.set_title('Perbandingan Waktu Komputasi', fontsize=14, fontweight='bold')
            ax2.grid(True, alpha=0.3, axis='y')
            
            plt.tight_layout()
            st.pyplot(fig)
        
        with tab4:
            # Hanya untuk metode adaptif
            adaptive_methods = {k: v for k, v in results.items() if k in ['rk45', 'radau', 'bdf']}
            
            if adaptive_methods:
                fig, ax = plt.subplots(figsize=(12, 6))
                
                for method_key, result in adaptive_methods.items():
                    if len(result['t']) > 1:
                        dt = np.diff(result['t'])
                        ax.semilogy(result['t'][:-1], dt, 
                                   color=colors.get(method_key, 'gray'),
                                   linewidth=2,
                                   marker='o',
                                   markersize=4,
                                   label=f"{labels[method_key]}",
                                   alpha=0.7)
                
                ax.axhline(y=h_euler, color='r', linestyle='--', linewidth=2, 
                          label=f'Euler Fixed (h={h_euler})')
                
                ax.set_xlabel('Waktu (t)', fontsize=12)
                ax.set_ylabel('Step Size (h)', fontsize=12)
                ax.set_title('Adaptive Step Size: Metode Adaptif', fontsize=14, fontweight='bold')
                ax.grid(True, alpha=0.3)
                ax.legend()
                
                plt.tight_layout()
                st.pyplot(fig)
            else:
                st.info("Tidak ada metode adaptif yang dipilih untuk ditampilkan.")
        
        # ========================================================================
        # KESIMPULAN
        # ========================================================================
        st.markdown("---")
        st.markdown('<div class="sub-header">💡 Kesimpulan dan Analisis</div>', unsafe_allow_html=True)
        
        # Hitung statistik
        successful_methods = [m for m in results.values() if 'Berhasil' in m['status']]
        failed_methods = [m for m in results.values() if 'Gagal' in m['status']]
        
        if successful_methods:
            best_method = min(successful_methods, key=lambda x: x['nfev'])
            best_method_name = [k for k, v in results.items() if v == best_method][0]
            
            st.markdown(f"""
        <div class="success-box">
        <h4>✅ Metode yang Berhasil:</h4>
        <ul>
            <li>Jumlah metode berhasil: {len(successful_methods)}</li>
            <li>Metode paling efisien: <strong>{labels[best_method_name]}</strong> 
                ({best_method['nfev']:,} evaluasi fungsi)</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
        
        if failed_methods:
            st.markdown(f"""
            <div class="warning-box">
            <h4>⚠️ Metode yang Gagal:</h4>
            <ul>
                <li>Jumlah metode gagal: {len(failed_methods)}</li>
                <li>Metode eksplisit dengan step size tetap cenderung gagal pada sistem kaku</li>
            </ul>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="info-box">
        <h4>📚 Penjelasan:</h4>
        <ul>
            <li><strong>Metode Eksplisit (Euler, RK4):</strong> Memiliki stability region terbatas, 
                sehingga gagal pada sistem kaku dengan μ besar.</li>
            <li><strong>RK45 (Adaptif):</strong> Berhasil namun memerlukan banyak evaluasi fungsi 
                karena harus menggunakan step size sangat kecil.</li>
            <li><strong>Stiff Solvers (Radau, BDF):</strong> A-stable, dapat menggunakan step size 
                lebih besar, sehingga lebih efisien untuk sistem kaku.</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

else:
    st.info("👆 Klik tombol 'Jalankan Simulasi' untuk memulai analisis!")

# ============================================================================
# FOOTER
# ============================================================================
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem;">
    <p><strong>TUGAS AKHIR 10 (TA-10)</strong></p>
    <p>Simulasi Sistem Kaku (Stiff ODEs) & Analisis Kestabilan Numerik</p>
    <p>Mata Kuliah: Pemodelan dan Simulasi / Metode Numerik</p>
</div>
""", unsafe_allow_html=True)

