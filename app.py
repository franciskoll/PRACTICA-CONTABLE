import streamlit as st
import pandas as pd
import json
import hashlib
import datetime
import io
from supabase import create_client, Client

# Importaciones para generación de PDF con ReportLab
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

# ==========================================
# CONFIGURACIÓN DE PÁGINA Y ESTILO VISUAL
# ==========================================
st.set_page_config(
    page_title="Sistema Contable Educativo",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

def aplicar_estilos_modernos():
    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        /* Contenedor principal más limpio */
        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 3rem;
            max-width: 1380px;
        }

        /* Banner Superior (Hero Header) */
        .hero-banner {
            background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 60%, #2563EB 100%);
            padding: 1.6rem 2rem;
            border-radius: 14px;
            color: #FFFFFF;
            margin-bottom: 1.5rem;
            box-shadow: 0 10px 25px -5px rgba(30, 58, 138, 0.25);
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        .hero-banner h1 {
            color: #FFFFFF !important;
            font-size: 1.75rem;
            font-weight: 700;
            margin: 0 0 0.35rem 0;
            letter-spacing: -0.02em;
        }
        .hero-banner p {
            color: #DBEAFE;
            font-size: 0.95rem;
            margin: 0;
            font-weight: 400;
        }
        .hero-badge {
            display: inline-block;
            background: rgba(255, 255, 255, 0.16);
            backdrop-filter: blur(6px);
            padding: 0.25rem 0.75rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            color: #EFF6FF;
            margin-bottom: 0.6rem;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        /* Tarjetas de Métricas (KPIs) */
        div[data-testid="stMetric"] {
            background-color: var(--secondary-background-color);
            border: 1px solid rgba(148, 163, 184, 0.25);
            border-left: 4px solid #2563EB;
            padding: 1rem 1.2rem;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        div[data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(15, 23, 42, 0.08);
        }
        div[data-testid="stMetricLabel"] {
            font-size: 0.82rem !important;
            font-weight: 600 !important;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            opacity: 0.8;
        }
        div[data-testid="stMetricValue"] {
            font-size: 1.45rem !important;
            font-weight: 700 !important;
        }

        /* Pestañas (Tabs) estilo píldora moderna */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background-color: var(--secondary-background-color);
            padding: 6px;
            border-radius: 12px;
            border: 1px solid rgba(148, 163, 184, 0.2);
            margin-bottom: 1rem;
        }
        .stTabs [data-baseweb="tab"] {
            height: 40px;
            border-radius: 8px;
            padding: 0 16px;
            font-weight: 600;
            font-size: 0.88rem;
            border: none;
            background-color: transparent;
            transition: all 0.2s ease;
        }
        .stTabs [aria-selected="true"] {
            background-color: #2563EB !important;
            color: #FFFFFF !important;
            box-shadow: 0 2px 6px rgba(37, 99, 235, 0.35);
        }

        /* Botones redondeados con transiciones */
        .stButton > button, .stDownloadButton > button, div[data-testid="stFormSubmitButton"] > button {
            border-radius: 10px;
            font-weight: 600;
            padding: 0.45rem 1.1rem;
            transition: all 0.18s ease;
            border: 1px solid rgba(148, 163, 184, 0.3);
        }
        .stButton > button[kind="primary"], div[data-testid="stFormSubmitButton"] > button[kind="primary"] {
            background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
            border: none;
            color: white;
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
        }
        .stButton > button[kind="primary"]:hover, div[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
            box-shadow: 0 6px 16px rgba(37, 99, 235, 0.4);
            transform: translateY(-1px);
        }

        /* Formularios y contenedores */
        div[data-testid="stForm"] {
            background-color: var(--secondary-background-color);
            padding: 1.4rem;
            border-radius: 14px;
            border: 1px solid rgba(148, 163, 184, 0.22);
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.03);
        }

        /* Tarjeta de perfil en Sidebar */
        .sidebar-profile-card {
            background: linear-gradient(145deg, rgba(37, 99, 235, 0.1), rgba(15, 23, 42, 0.05));
            border: 1px solid rgba(37, 99, 235, 0.25);
            border-radius: 12px;
            padding: 0.9rem 1rem;
            margin-bottom: 1rem;
        }
        .sidebar-profile-title {
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #2563EB;
            font-weight: 700;
            margin-bottom: 0.3rem;
        }
        .sidebar-profile-name {
            font-size: 1rem;
            font-weight: 700;
            margin-bottom: 0.25rem;
        }
        .sidebar-profile-meta {
            font-size: 0.8rem;
            opacity: 0.85;
            line-height: 1.35;
        }

        /* Tarjeta de Asiento en Libro Diario */
        .asiento-header-bar {
            background: linear-gradient(90deg, rgba(37, 99, 235, 0.12) 0%, rgba(148, 163, 184, 0.05) 100%);
            border-left: 4px solid #2563EB;
            padding: 0.55rem 0.9rem;
            border-radius: 8px;
            font-weight: 600;
            font-size: 0.92rem;
            margin-bottom: 0.5rem;
        }
        .asiento-header-ajuste {
            background: linear-gradient(90deg, rgba(217, 119, 6, 0.15) 0%, rgba(148, 163, 184, 0.05) 100%);
            border-left: 4px solid #D97706;
        }

        /* Encabezados de sección */
        h2 {
            font-weight: 700 !important;
            letter-spacing: -0.015em;
            padding-bottom: 0.3rem;
            border-bottom: 2px solid rgba(37, 99, 235, 0.18);
            margin-bottom: 1rem !important;
        }
        h3 {
            font-weight: 600 !important;
            font-size: 1.15rem !important;
        }

        /* Tablas y DataFrames */
        div[data-testid="stDataFrame"] {
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid rgba(148, 163, 184, 0.22);
        }
    </style>
    """, unsafe_allow_html=True)

aplicar_estilos_modernos()

# ==========================================
# 0. CONEXIÓN A SUPABASE Y CONSTANTES
# ==========================================

ESCUELAS_DISPONIBLES = [
    "Escuela Técnica N.º 1 \"Independencia Argentina\"",
    "Escuela Técnica N.º 1 de Villa de Leales",
    "Instituto de Enseñanza Superior Alfredo Coviello",
    "Otra Institución"
]

@st.cache_resource
def init_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

supabase = init_supabase()

# ==========================================
# 1. BASE DE DATOS Y PERSISTENCIA (SUPABASE)
# ==========================================

def hash_pass(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def calcular_metricas_estado_alumno(datos_estado: dict):
    """Calcula métricas contables, totales por rubro (pre y post ajuste) y cantidad de asientos."""
    if not datos_estado:
        return {
            "cant_asientos": 0,
            "cant_operativos": 0,
            "cant_ajustes": 0,
            "cant_terceros": 0,
            "cant_articulos": 0,
            "activo_pre": 0.0,
            "pasivo_pre": 0.0,
            "pn_base_pre": 0.0,
            "resultado_pre": 0.0,
            "pn_total_pre": 0.0,
            "activo_post": 0.0,
            "pasivo_post": 0.0,
            "pn_base_post": 0.0,
            "resultado_post": 0.0,
            "pn_total_post": 0.0,
            "por_cuenta_post": {}
        }

    asientos = datos_estado.get("libro_diario", [])
    plan = datos_estado.get("plan_cuentas", [])
    terceros = datos_estado.get("padron_terceros", [])
    articulos = datos_estado.get("padron_articulos", [])

    cant_asientos = len(asientos)
    cant_ajustes = sum(1 for a in asientos if a.get("Tipo_Asiento") == "Ajuste de Auditoría")
    cant_operativos = cant_asientos - cant_ajustes

    # Acumulamos movimientos por cuenta (pre-ajuste y ajustes)
    cuentas_set = list(dict.fromkeys(plan + [
        r["Cuenta"] for a in asientos for r in a.get("Renglones", []) if r.get("Cuenta")
    ]))

    s_debe = {c: 0.0 for c in cuentas_set}
    s_haber = {c: 0.0 for c in cuentas_set}
    a_debe = {c: 0.0 for c in cuentas_set}
    a_haber = {c: 0.0 for c in cuentas_set}

    for a in asientos:
        es_aj = a.get("Tipo_Asiento") == "Ajuste de Auditoría"
        for r in a.get("Renglones", []):
            cta = r.get("Cuenta")
            if not cta:
                continue
            monto = float(r.get("Monto", 0.0))
            if es_aj:
                if r.get("Tipo") == "Debe":
                    a_debe[cta] = a_debe.get(cta, 0.0) + monto
                else:
                    a_haber[cta] = a_haber.get(cta, 0.0) + monto
            else:
                if r.get("Tipo") == "Debe":
                    s_debe[cta] = s_debe.get(cta, 0.0) + monto
                else:
                    s_haber[cta] = s_haber.get(cta, 0.0) + monto

    activo_pre = pasivo_pre = pn_base_pre = ingresos_pre = egresos_pre = 0.0
    activo_post = pasivo_post = pn_base_post = ingresos_post = egresos_post = 0.0
    por_cuenta_post = {}

    for cta in cuentas_set:
        prefijo = cta.strip().split(" ")[0] if cta.strip() else ""
        # Saldo neto pre-ajuste (Deudor positivo, Acreedor negativo)
        neto_pre = s_debe.get(cta, 0.0) - s_haber.get(cta, 0.0)
        # Saldo neto post-ajuste
        neto_post = (s_debe.get(cta, 0.0) + a_debe.get(cta, 0.0)) - (s_haber.get(cta, 0.0) + a_haber.get(cta, 0.0))
        por_cuenta_post[cta] = neto_post

        # Clasificación estándar por código inicial (1=Activo, 2=Pasivo, 3=PN, 4=Ingresos/Ganancias, 5=Egresos/Pérdidas)
        if prefijo.startswith("1."):
            activo_pre += neto_pre
            activo_post += neto_post
        elif prefijo.startswith("2."):
            pasivo_pre += (-neto_pre)
            pasivo_post += (-neto_post)
        elif prefijo.startswith("3."):
            pn_base_pre += (-neto_pre)
            pn_base_post += (-neto_post)
        elif prefijo.startswith("4."):
            ingresos_pre += (-neto_pre)
            ingresos_post += (-neto_post)
        elif prefijo.startswith("5."):
            egresos_pre += neto_pre
            egresos_post += neto_post

    resultado_pre = ingresos_pre - egresos_pre
    resultado_post = ingresos_post - egresos_post

    return {
        "cant_asientos": cant_asientos,
        "cant_operativos": cant_operativos,
        "cant_ajustes": cant_ajustes,
        "cant_terceros": len(terceros),
        "cant_articulos": len(articulos),
        "activo_pre": activo_pre,
        "pasivo_pre": pasivo_pre,
        "pn_base_pre": pn_base_pre,
        "resultado_pre": resultado_pre,
        "pn_total_pre": pn_base_pre + resultado_pre,
        "activo_post": activo_post,
        "pasivo_post": pasivo_post,
        "pn_base_post": pn_base_post,
        "resultado_post": resultado_post,
        "pn_total_post": pn_base_post + resultado_post,
        "por_cuenta_post": por_cuenta_post
    }

def cargar_caso_modelo_db():
    """Carga los valores esperados (Caso Modelo) configurados por el docente."""
    default_modelo = {
        "nombre_practico": "Práctico Integrador General",
        "asientos_esperados": 0,
        "activo_esperado": 0.0,
        "pasivo_esperado": 0.0,
        "pn_esperado": 0.0,
        "resultado_esperado": 0.0,
        "tolerancia_pesos": 1.0,
        "saldos_cuentas_esperados": {}
    }
    try:
        res = supabase.table("estado_alumno").select("datos_json").eq("username", "caso_modelo").execute()
        if res.data and res.data[0].get("datos_json"):
            raw = res.data[0]["datos_json"]
            parsed = json.loads(raw) if isinstance(raw, str) else raw
            if isinstance(parsed, dict) and "caso_modelo" in parsed:
                default_modelo.update(parsed["caso_modelo"])
            elif isinstance(parsed, dict):
                default_modelo.update(parsed)
    except Exception as e:
        print(f"Error cargando caso_modelo: {e}")
    return default_modelo

def guardar_caso_modelo_db(modelo_dict: dict):
    """Guarda los valores esperados (Caso Modelo) del docente en Supabase."""
    payload = json.dumps({"caso_modelo": modelo_dict}, indent=2)
    try:
        # Si existe clave foránea de estado_alumno.username hacia usuarios.username,
        # aseguramos primero el registro técnico 'caso_modelo' en usuarios.
        u_res = supabase.table("usuarios").select("username").eq("username", "caso_modelo").execute()
        if not u_res.data:
            try:
                supabase.table("usuarios").insert({
                    "username": "caso_modelo",
                    "password": hash_pass("caso_modelo_interno_no_login"),
                    "nombre_alumno": "Caso Modelo (Referencia Docente)",
                    "escuela": "Sistema Interno",
                    "curso": "Referencia"
                }).execute()
            except Exception:
                try:
                    supabase.table("usuarios").insert({
                        "username": "caso_modelo",
                        "password": hash_pass("caso_modelo_interno_no_login"),
                        "nombre_alumno": "Caso Modelo (Referencia Docente)",
                        "curso": "Sistema Interno | Referencia"
                    }).execute()
                except Exception:
                    pass

        res = supabase.table("estado_alumno").select("username").eq("username", "caso_modelo").execute()
        if res.data:
            supabase.table("estado_alumno").update({"datos_json": payload}).eq("username", "caso_modelo").execute()
        else:
            supabase.table("estado_alumno").insert({"username": "caso_modelo", "datos_json": payload}).execute()
        registrar_log("admin", "GUARDAR_CASO_MODELO", f"Actualizado caso modelo: {modelo_dict.get('nombre_practico', '')}")
        return True, ""
    except Exception as e:
        msg = str(e)
        print(f"Error guardando caso_modelo: {msg}")
        return False, msg

def init_db():
    res = supabase.table("usuarios").select("username").eq("username", "admin").execute()
    if not res.data:
        try:
            supabase.table("usuarios").insert({
                "username": "admin",
                "password": hash_pass("admin123"),
                "nombre_alumno": "Profesor / Administrador",
                "escuela": "Administración Central",
                "curso": "Docente"
            }).execute()
        except Exception:
            supabase.table("usuarios").insert({
                "username": "admin",
                "password": hash_pass("admin123"),
                "nombre_alumno": "Profesor / Administrador",
                "curso": "Docente"
            }).execute()

def registrar_log(username, accion, detalle=""):
    try:
        fecha_actual = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        supabase.table("logs_actividad").insert({
            "username": username,
            "fecha_hora": fecha_actual,
            "accion": accion,
            "detalle": detalle
        }).execute()
    except Exception as e:
        print(f"Error registrando log: {e}")

def registrar_usuario(username, password, nombre_alumno, escuela, curso):
    try:
        try:
            supabase.table("usuarios").insert({
                "username": username,
                "password": hash_pass(password),
                "nombre_alumno": nombre_alumno,
                "escuela": escuela,
                "curso": curso
            }).execute()
        except Exception:
            supabase.table("usuarios").insert({
                "username": username,
                "password": hash_pass(password),
                "nombre_alumno": nombre_alumno,
                "curso": f"{escuela} | {curso}"
            }).execute()
        
        plan_base = [
            "1.1.01 Caja", "1.1.02 Banco Nación c/c",
            "1.2.01 Deudores por Ventas (Clientes)", "1.2.02 Deudores Morosos", "1.2.03 Deudores Incobrables",
            "1.3.01 Mercaderías (Stock)", "1.4.01 Muebles y Útiles",
            "1.4.02 Depreciación Acumulada Muebles y Útiles", "2.1.01 Proveedores",
            "2.1.02 Obligaciones a Pagar", "3.1.01 Capital Social", "4.1.01 Ventas",
            "4.1.02 Devolución de Ventas", "4.2.01 Sobrante de Caja", 
            "5.1.01 Costo de Mercaderías Vendidas (CMV)",
            "5.1.02 Gastos Generales", "5.1.03 Devolución de Compras",
            "5.2.01 Faltante de Caja", "5.2.02 Depreciación Muebles y Útiles"
        ]
        
        datos_iniciales = {
            "alumno_nombre": nombre_alumno,
            "alumno_escuela": escuela,
            "alumno_curso": curso,
            "plan_cuentas": plan_base,
            "padron_terceros": [],
            "padron_articulos": [],
            "libro_diario": [],
            "submayores": {"Clientes": [], "Proveedores": [], "Stock_Fisico": [], "Stock_Valorizado": {}}
        }
        
        supabase.table("estado_alumno").insert({
            "username": username,
            "datos_json": json.dumps(datos_iniciales)
        }).execute()

        registrar_log(username, "REGISTRO_CUENTA", f"Nuevo registro: {nombre_alumno} ({escuela} - {curso})")
        return True
    except Exception as e:
        return False

def verificar_credenciales(username, password):
    res = supabase.table("usuarios").select("*").eq("username", username).eq("password", hash_pass(password)).execute()
    return len(res.data) > 0

def cargar_estado_db(username):
    try:
        res = supabase.table("estado_alumno").select("datos_json").eq("username", username).execute()
        if res.data and res.data[0].get("datos_json"):
            datos_raw = res.data[0]["datos_json"]
            datos = json.loads(datos_raw) if isinstance(datos_raw, str) else datos_raw
            
            for renglon in datos.get("libro_diario", []):
                if isinstance(renglon.get("Fecha"), str):
                    renglon["Fecha"] = datetime.date.fromisoformat(renglon["Fecha"])
                if isinstance(renglon.get("Fecha_Vencimiento"), str):
                    renglon["Fecha_Vencimiento"] = datetime.date.fromisoformat(renglon["Fecha_Vencimiento"])
                    
            for clave, movs in datos.get("submayores", {}).items():
                if isinstance(movs, list):
                    for m in movs:
                        if isinstance(m.get("Fecha"), str):
                            m["Fecha"] = datetime.date.fromisoformat(m["Fecha"])
                        if isinstance(m.get("Fecha_Vencimiento"), str):
                            m["Fecha_Vencimiento"] = datetime.date.fromisoformat(m["Fecha_Vencimiento"])
                elif isinstance(movs, dict):
                    for art, registros in movs.items():
                        for r in registros:
                            if isinstance(r.get("Fecha"), str):
                                r["Fecha"] = datetime.date.fromisoformat(r["Fecha"])
            return datos
    except Exception as e:
        print(f"Error al cargar estado de {username}: {e}")
    return None

def guardar_estado_db(username):
    if username == "admin":
        return
        
    def serializar_fecha(o):
        if isinstance(o, (datetime.date, datetime.datetime)):
            return o.isoformat()

    datos_exportar = {
        "alumno_nombre": st.session_state.get("alumno_nombre", ""),
        "alumno_escuela": st.session_state.get("alumno_escuela", ""),
        "alumno_curso": st.session_state.get("alumno_curso", ""),
        "plan_cuentas": st.session_state.get("plan_cuentas", []),
        "padron_terceros": st.session_state.get("padron_terceros", []),
        "padron_articulos": st.session_state.get("padron_articulos", []),
        "libro_diario": st.session_state.get("libro_diario", []),
        "submayores": st.session_state.get("submayores", {})
    }
    
    json_str = json.dumps(datos_exportar, default=serializar_fecha, indent=2)
    supabase.table("estado_alumno").update({"datos_json": json_str}).eq("username", username).execute()

def obtener_todos_usuarios():
    res = supabase.table("usuarios").select("*").neq("username", "admin").neq("username", "caso_modelo").execute()
    lista = []
    for u in res.data:
        esc = u.get("escuela")
        cur = u.get("curso", "")
        if not esc:
            if " | " in cur:
                esc, cur = cur.split(" | ", 1)
            else:
                esc = "Sin especificar"
        lista.append((u["username"], u["nombre_alumno"], esc, cur))
    return lista

def obtener_datos_usuario(username):
    res = supabase.table("usuarios").select("*").eq("username", username).execute()
    if res.data:
        u = res.data[0]
        esc = u.get("escuela")
        cur = u.get("curso", "")
        if not esc:
            if " | " in cur:
                esc, cur = cur.split(" | ", 1)
            else:
                esc = "Sin especificar"
        return (u["username"], u["nombre_alumno"], esc, cur)
    return None

def admin_actualizar_usuario(old_username, nuevo_nombre, nueva_escuela, nuevo_curso):
    try:
        supabase.table("usuarios").update({
            "nombre_alumno": nuevo_nombre,
            "escuela": nueva_escuela,
            "curso": nuevo_curso
        }).eq("username", old_username).execute()
    except Exception:
        supabase.table("usuarios").update({
            "nombre_alumno": nuevo_nombre,
            "curso": f"{nueva_escuela} | {nuevo_curso}"
        }).eq("username", old_username).execute()
    
    res = supabase.table("estado_alumno").select("datos_json").eq("username", old_username).execute()
    if res.data and res.data[0].get("datos_json"):
        datos_raw = res.data[0]["datos_json"]
        datos = json.loads(datos_raw) if isinstance(datos_raw, str) else datos_raw
        datos["alumno_nombre"] = nuevo_nombre
        datos["alumno_escuela"] = nueva_escuela
        datos["alumno_curso"] = nuevo_curso
        supabase.table("estado_alumno").update({"datos_json": json.dumps(datos)}).eq("username", old_username).execute()

    registrar_log("admin", "MODIFICACION_USUARIO", f"Actualizados datos de {old_username} ({nueva_escuela} - {nuevo_curso})")

def admin_reset_password(username, nueva_clave):
    supabase.table("usuarios").update({"password": hash_pass(nueva_clave)}).eq("username", username).execute()
    registrar_log("admin", "RESET_PASSWORD", f"Restablecida clave de {username}")

def eliminar_usuario(username):
    supabase.table("estado_alumno").delete().eq("username", username).execute()
    supabase.table("logs_actividad").delete().eq("username", username).execute()
    supabase.table("usuarios").delete().eq("username", username).execute()
    registrar_log("admin", "ELIMINAR_USUARIO", f"Usuario eliminado: {username}")

def admin_reiniciar_asientos_usuario(username):
    res = supabase.table("estado_alumno").select("datos_json").eq("username", username).execute()
    if res.data and res.data[0].get("datos_json"):
        datos_raw = res.data[0]["datos_json"]
        datos = json.loads(datos_raw) if isinstance(datos_raw, str) else datos_raw
        
        datos["libro_diario"] = []
        datos["submayores"] = {
            "Clientes": [], 
            "Proveedores": [], 
            "Stock_Fisico": [], 
            "Stock_Valorizado": {}
        }
        
        json_str = json.dumps(datos)
        supabase.table("estado_alumno").update({"datos_json": json_str}).eq("username", username).execute()
        registrar_log("admin", "REINICIAR_ASIENTOS", f"Se reiniciaron los asientos del usuario: {username}")

def obtener_logs_auditoria():
    res = supabase.table("logs_actividad").select("id, username, fecha_hora, accion, detalle").order("id", desc=True).limit(200).execute()
    return res.data

# ==========================================
# RECONSTRUCCIÓN DE SUBMAYORES Y ORDENAMIENTO
# ==========================================

def recalcular_submayores():
    """Recalcula íntegramente los submayores a partir del Libro Diario vigente ordenado cronológicamente."""
    nuevos_submayores = {
        "Clientes": [],
        "Proveedores": [],
        "Stock_Fisico": [],
        "Stock_Valorizado": {}
    }
    
    diario_ordenado = sorted(st.session_state.libro_diario, key=lambda x: (x.get("Fecha"), x.get("Asiento", 0)))

    for asiento in diario_ordenado:
        tercero = asiento.get("Tercero", "N/A")
        tipo_op = asiento.get("Operación", "")
        fecha = asiento.get("Fecha")
        fecha_venc = asiento.get("Fecha_Vencimiento", fecha)
        concepto = asiento.get("Concepto", "")
        
        monto_debe = sum([r["Monto"] for r in asiento["Renglones"] if r["Tipo"] == "Debe"])
        monto_haber = sum([r["Monto"] for r in asiento["Renglones"] if r["Tipo"] == "Haber"])
        monto_total = max(monto_debe, monto_haber)
        
        if tercero not in ["N/A", "Sin especificar"]:
            if tipo_op == "Venta":
                monto_ctactte_cli = sum([r["Monto"] for r in asiento["Renglones"] if "cliente" in r["Cuenta"].lower() or "deudores" in r["Cuenta"].lower()])
                monto_cobrado_contado = max(0.0, monto_total - monto_ctactte_cli)
                
                es_pendiente = monto_ctactte_cli > 0 or (fecha_venc != fecha and fecha_venc is not None)
                estado = "Pendiente" if es_pendiente else "Cobrado"
                
                debe_val = monto_total
                haber_val = monto_cobrado_contado
                
                nuevos_submayores["Clientes"].append({
                    "Fecha": fecha,
                    "Fecha_Vencimiento": fecha_venc if fecha_venc is not None else fecha,
                    "Cliente": tercero,
                    "Concepto": f"Venta - {concepto}",
                    "Debe (Venta/Cargo)": debe_val,
                    "Haber (Cobro/Pago)": haber_val,
                    "Estado": estado
                })
            elif tipo_op == "Cobro":
                nuevos_submayores["Clientes"].append({
                    "Fecha": fecha,
                    "Fecha_Vencimiento": fecha,
                    "Cliente": tercero,
                    "Concepto": f"Cobro - {concepto}",
                    "Debe (Venta/Cargo)": 0.0,
                    "Haber (Cobro/Pago)": monto_total,
                    "Estado": "Cobrado"
                })
            elif tipo_op == "Devolución de Venta":
                nuevos_submayores["Clientes"].append({
                    "Fecha": fecha,
                    "Fecha_Vencimiento": fecha,
                    "Cliente": tercero,
                    "Concepto": f"Devolución de Venta - {concepto}",
                    "Debe (Venta/Cargo)": 0.0,
                    "Haber (Cobro/Pago)": monto_total,
                    "Estado": "Anulación / Nota de Crédito"
                })
            elif tipo_op == "Compra":
                monto_ctactte = sum([r["Monto"] for r in asiento["Renglones"] if "proveedor" in r["Cuenta"].lower() or "obligaciones" in r["Cuenta"].lower()])
                monto_pagado_contado = max(0.0, monto_total - monto_ctactte)
                
                es_pendiente = monto_ctactte > 0 or (fecha_venc != fecha and fecha_venc is not None)
                estado = "Pendiente" if es_pendiente else "Pagado"
                
                haber_val = monto_total
                debe_val = monto_pagado_contado
                
                nuevos_submayores["Proveedores"].append({
                    "Fecha": fecha,
                    "Fecha_Vencimiento": fecha_venc if fecha_venc is not None else fecha,
                    "Proveedor": tercero,
                    "Concepto": f"Compra - {concepto}",
                    "Debe (Pago)": debe_val,
                    "Haber (Compra/Deuda)": haber_val,
                    "Estado": estado
                })
            elif tipo_op == "Pago":
                nuevos_submayores["Proveedores"].append({
                    "Fecha": fecha,
                    "Fecha_Vencimiento": fecha,
                    "Proveedor": tercero,
                    "Concepto": f"Pago - {concepto}",
                    "Debe (Pago)": monto_total,
                    "Haber (Compra/Deuda)": 0.0,
                    "Estado": "Pagado"
                })
            elif tipo_op == "Devolución de Compra":
                nuevos_submayores["Proveedores"].append({
                    "Fecha": fecha,
                    "Fecha_Vencimiento": fecha,
                    "Proveedor": tercero,
                    "Concepto": f"Devolución de Compra - {concepto}",
                    "Debe (Pago)": monto_total,
                    "Haber (Compra/Deuda)": 0.0,
                    "Estado": "Anulación / Nota de Crédito"
                })
            elif tipo_op in ["Ajuste Contable", "Reclasificación de Pago", "Otra Operación"]:
                if any("cliente" in r["Cuenta"].lower() or "deudores" in r["Cuenta"].lower() for r in asiento["Renglones"]):
                    d_aj = sum([r["Monto"] for r in asiento["Renglones"] if r["Tipo"] == "Debe" and ("cliente" in r["Cuenta"].lower() or "deudores" in r["Cuenta"].lower())])
                    h_aj = sum([r["Monto"] for r in asiento["Renglones"] if r["Tipo"] == "Haber" and ("cliente" in r["Cuenta"].lower() or "deudores" in r["Cuenta"].lower())])
                    nuevos_submayores["Clientes"].append({
                        "Fecha": fecha,
                        "Fecha_Vencimiento": fecha,
                        "Cliente": tercero,
                        "Concepto": f"Ajuste - {concepto}",
                        "Debe (Venta/Cargo)": d_aj,
                        "Haber (Cobro/Pago)": h_aj,
                        "Estado": "Ajustado"
                    })
                if any("proveedor" in r["Cuenta"].lower() or "obligaciones" in r["Cuenta"].lower() for r in asiento["Renglones"]):
                    d_aj = sum([r["Monto"] for r in asiento["Renglones"] if r["Tipo"] == "Debe" and ("proveedor" in r["Cuenta"].lower() or "obligaciones" in r["Cuenta"].lower())])
                    h_aj = sum([r["Monto"] for r in asiento["Renglones"] if r["Tipo"] == "Haber" and ("proveedor" in r["Cuenta"].lower() or "obligaciones" in r["Cuenta"].lower())])
                    nuevos_submayores["Proveedores"].append({
                        "Fecha": fecha,
                        "Fecha_Vencimiento": fecha,
                        "Proveedor": tercero,
                        "Concepto": f"Ajuste - {concepto}",
                        "Debe (Pago)": d_aj,
                        "Haber (Compra/Deuda)": h_aj,
                        "Estado": "Ajustado"
                    })

        terceros_extra = asiento.get("Terceros_Afectados", [])
        for t_ext in terceros_extra:
            t_nombre = t_ext.get("Tercero")
            t_tipo = t_ext.get("Tipo_Entidad")
            monto_t = t_ext.get("Monto", 0.0)
            tipo_mov = t_ext.get("Movimiento", "")

            if t_tipo == "Cliente" and t_nombre:
                d_val = monto_t if tipo_mov == "Debe" else 0.0
                h_val = monto_t if tipo_mov == "Haber" else 0.0
                nuevos_submayores["Clientes"].append({
                    "Fecha": fecha,
                    "Fecha_Vencimiento": fecha,
                    "Cliente": t_nombre,
                    "Concepto": f"Reclasificación - {concepto}",
                    "Debe (Venta/Cargo)": d_val,
                    "Haber (Cobro/Pago)": h_val,
                    "Estado": "Ajustado"
                })
            elif t_tipo == "Proveedor" and t_nombre:
                d_val = monto_t if tipo_mov == "Debe" else 0.0
                h_val = monto_t if tipo_mov == "Haber" else 0.0
                nuevos_submayores["Proveedores"].append({
                    "Fecha": fecha,
                    "Fecha_Vencimiento": fecha,
                    "Proveedor": t_nombre,
                    "Concepto": f"Reclasificación - {concepto}",
                    "Debe (Pago)": d_val,
                    "Haber (Compra/Deuda)": h_val,
                    "Estado": "Ajustado"
                })

        mov_stk = asiento.get("Mov_Stock", "Ninguno")
        art_stk = asiento.get("Art_Stock")
        cant_stk = asiento.get("Cant_Stock", 0)
        pu_stk = asiento.get("PU_Stock", 0.0)

        if mov_stk != "Ninguno" and art_stk and cant_stk > 0:
            hist_sf = [m for m in nuevos_submayores["Stock_Fisico"] if m["Artículo"] == art_stk]
            stock_f_prev = hist_sf[-1]["Stock Final"] if hist_sf else 0
            
            if mov_stk == "Entrada (Compra)":
                e_sf, s_sf = cant_stk, 0
            elif mov_stk == "Salida (Venta)":
                e_sf, s_sf = 0, cant_stk
            elif mov_stk == "Entrada por Devolución de Venta":
                e_sf, s_sf = cant_stk, 0
            elif mov_stk == "Salida por Devolución de Compra":
                e_sf, s_sf = 0, cant_stk
            else:
                e_sf, s_sf = 0, 0

            stock_f_nuevo = stock_f_prev + e_sf - s_sf

            nuevos_submayores["Stock_Fisico"].append({
                "Fecha": fecha, "Artículo": art_stk, "Movimiento": mov_stk,
                "Entrada": e_sf, "Salida": s_sf, "Stock Final": stock_f_nuevo
            })

            fichas = nuevos_submayores["Stock_Valorizado"]
            if art_stk not in fichas:
                fichas[art_stk] = []

            historial_art = fichas[art_stk]
            cant_saldo_prev = historial_art[-1]["Saldo Cantidad"] if historial_art else 0
            monto_saldo_prev = historial_art[-1]["Saldo Total"] if historial_art else 0.0
            ppp_prev = historial_art[-1]["Saldo PPP"] if historial_art else 0.0

            if mov_stk in ["Entrada (Compra)", "Entrada por Devolución de Venta"]:
                e_cant, e_pu = cant_stk, pu_stk if mov_stk == "Entrada (Compra)" else ppp_prev
                e_total = e_cant * e_pu
                s_cant, s_pu, s_total = 0, 0.0, 0.0

                cant_saldo_n = cant_saldo_prev + e_cant
                monto_saldo_n = monto_saldo_prev + e_total
                ppp_n = monto_saldo_n / cant_saldo_n if cant_saldo_n > 0 else 0.0
            else:
                e_cant, e_pu, e_total = 0, 0.0, 0.0
                s_cant = cant_stk
                s_pu = ppp_prev
                s_total = s_cant * s_pu

                cant_saldo_n = max(0, cant_saldo_prev - s_cant)
                monto_saldo_n = max(0.0, monto_saldo_prev - s_total)
                ppp_n = ppp_prev if cant_saldo_n > 0 else 0.0

            historial_art.append({
                "Fecha": fecha, "Concepto": concepto,
                "E. Cant": e_cant, "E. PU": e_pu, "E. Total": e_total,
                "S. Cant": s_cant, "S. PU": s_pu, "S. Total": s_total,
                "Saldo Cantidad": cant_saldo_n, "Saldo PPP": ppp_n, "Saldo Total": monto_saldo_n
            })

    st.session_state.submayores = nuevos_submayores

def reordenar_y_renumerar_asientos():
    """Ordena cronológicamente los asientos por fecha y asigna números de asiento correlativos."""
    if st.session_state.get("libro_diario"):
        st.session_state.libro_diario = sorted(st.session_state.libro_diario, key=lambda x: x.get("Fecha"))
        for idx, asiento in enumerate(st.session_state.libro_diario):
            asiento["Asiento"] = idx + 1
        recalcular_submayores()

# ==========================================
# 2. CONTROL DE ACCESO Y SESIÓN (LOGIN MODERNO)
# ==========================================

init_db()

if "autenticado" not in st.session_state:
    st.session_state["autenticado"] = False
    st.session_state["usuario"] = ""

if "asiento_form_id" not in st.session_state:
    st.session_state["asiento_form_id"] = 0

if not st.session_state["autenticado"]:
    col_izq, col_centro, col_der = st.columns([1, 2.2, 1])
    with col_centro:
        st.markdown("""
        <div class="hero-banner" style="text-align: center;">
            <div class="hero-badge">ENTORNO PEDAGÓGICO DE GESTIÓN CONTABLE</div>
            <h1>📚 Sistema Contable Educativo</h1>
            <p>Registración en Libro Diario, Mayores, Inventario PPP, Prebalance y Flujo de Caja</p>
        </div>
        """, unsafe_allow_html=True)
        
        tab_login, tab_registro, tab_recuperar = st.tabs([
            "🔐 Iniciar Sesión", 
            "📝 Registrarse", 
            "🔑 Recuperar Contraseña"
        ])
        
        with tab_login:
            with st.form("form_login_principal"):
                user_input = st.text_input("Usuario (DNI / Legajo)", placeholder="Ingresa tu DNI o usuario")
                pass_input = st.text_input("Contraseña", type="password", placeholder="••••••••")
                submit_login = st.form_submit_button("Ingresar al Taller", type="primary", use_container_width=True)

            if submit_login:
                user_clean = user_input.strip()
                if verificar_credenciales(user_clean, pass_input):
                    st.session_state["autenticado"] = True
                    st.session_state["usuario"] = user_clean
                    
                    if user_clean != "admin":
                        estado = cargar_estado_db(user_clean)
                        datos_u = obtener_datos_usuario(user_clean)
                        if estado:
                            st.session_state.alumno_nombre = estado.get("alumno_nombre", datos_u[1] if datos_u else "Alumno")
                            st.session_state.alumno_escuela = estado.get("alumno_escuela", datos_u[2] if datos_u else "Sin especificar")
                            st.session_state.alumno_curso = estado.get("alumno_curso", datos_u[3] if datos_u else "5° Año")
                            st.session_state.plan_cuentas = estado.get("plan_cuentas", [])
                            st.session_state.padron_terceros = estado.get("padron_terceros", [])
                            st.session_state.padron_articulos = estado.get("padron_articulos", [])
                            st.session_state.libro_diario = estado.get("libro_diario", [])
                            st.session_state.submayores = estado.get("submayores", {})
                            recalcular_submayores()
                    else:
                        st.session_state.alumno_nombre = "Profesor / Administrador"
                        st.session_state.alumno_escuela = "Administración Central"
                        st.session_state.alumno_curso = "Docente Maestro"
                        st.session_state.plan_cuentas = []
                        st.session_state.padron_terceros = []
                        st.session_state.padron_articulos = []
                        st.session_state.libro_diario = []
                        st.session_state.submayores = {}

                    registrar_log(user_clean, "INICIO_SESION", "Ingreso exitoso al sistema")
                    st.rerun()
                else:
                    st.error("Credenciales incorrectas. Verifica tu usuario y contraseña.")
                    
        with tab_registro:
            with st.form("form_registro_usuario", clear_on_submit=True):
                col_r1, col_r2 = st.columns(2)
                r_user = col_r1.text_input("Crear Usuario / DNI *", placeholder="Ej: 45123456")
                r_pass = col_r2.text_input("Crear Contraseña *", type="password", placeholder="Mínimo 4 caracteres")
                
                r_nom = st.text_input("Nombre Completo del Alumno *", placeholder="Apellido y Nombres")
                
                col_r3, col_r4 = st.columns(2)
                r_escuela_sel = col_r3.selectbox("Escuela / Institución *", ESCUELAS_DISPONIBLES)
                r_curso_sel = col_r4.selectbox("Curso / Año *", [
                    "4° Año", "5° Año", "6° Año", "7° Año", 
                    "1° Año Terciario", "2° Año Terciario", "3° Año Terciario", "Otro"
                ])
                
                col_r5, col_r6 = st.columns(2)
                r_otra_escuela = col_r5.text_input("Si elegiste 'Otra Institución', escríbela aquí:")
                r_division = col_r6.text_input("División / Turno (Opcional)", placeholder="Ej: 1ra División - Turno Mañana")
                
                submit_registro = st.form_submit_button("Crear Cuenta Estudiantil", type="primary", use_container_width=True)

            if submit_registro:
                usuario_clean = r_user.strip()
                pass_clean = r_pass.strip()
                nom_clean = r_nom.strip()
                
                escuela_final = r_otra_escuela.strip() if r_escuela_sel == "Otra Institución" else r_escuela_sel
                curso_final = f"{r_curso_sel} - {r_division.strip()}" if r_division.strip() else r_curso_sel

                if usuario_clean.lower() == "admin":
                    st.error("El nombre 'admin' está reservado.")
                elif not usuario_clean or not pass_clean or not nom_clean:
                    st.error("Completa todos los campos obligatorios marcados con (*).")
                elif r_escuela_sel == "Otra Institución" and not escuela_final:
                    st.error("Por favor, especifica el nombre de tu escuela o institución.")
                else:
                    if registrar_usuario(usuario_clean, pass_clean, nom_clean, escuela_final, curso_final):
                        st.success("¡Cuenta creada exitosamente! Ya puedes iniciar sesión en la pestaña 'Iniciar Sesión'.")
                    else:
                        st.warning("El nombre de usuario o DNI ya se encuentra registrado.")

        with tab_recuperar:
            with st.form("form_recuperar_pass", clear_on_submit=True):
                rec_user = st.text_input("Usuario / DNI")
                rec_nombre = st.text_input("Nombre Completo (tal como te registraste)")
                rec_pass_nueva = st.text_input("Nueva Contraseña", type="password")
                
                submit_rec = st.form_submit_button("Restablecer Contraseña", type="primary", use_container_width=True)

            if submit_rec:
                u_clean = rec_user.strip()
                n_clean = rec_nombre.strip()
                p_clean = rec_pass_nueva.strip()

                if u_clean and n_clean and p_clean:
                    res = supabase.table("usuarios").select("*").eq("username", u_clean).ilike("nombre_alumno", n_clean).execute()
                    if res.data:
                        supabase.table("usuarios").update({"password": hash_pass(p_clean)}).eq("username", u_clean).execute()
                        registrar_log(u_clean, "RECUPERACION_PASSWORD", "Restablecimiento de clave realizado")
                        st.success("¡Contraseña restablecida con éxito! Ya puedes iniciar sesión.")
                    else:
                        st.error("Los datos ingresados no coinciden.")
                else:
                    st.error("Completa todos los campos.")

    st.stop()

# ==========================================
# 3. ENTORNO DE TRABAJO CONTABLE
# ==========================================

usr_act = st.session_state["usuario"]

# Banner Superior Moderno
st.markdown(f"""
<div class="hero-banner">
    <div class="hero-badge">SISTEMA DE PRÁCTICA CONTABLE Y AUDITORÍA</div>
    <h1>📚 Taller Contable Integral</h1>
    <p>Registración por partida doble, mayores auxiliares, inventario PPP, prebalance de 8 columnas y proyección de caja.</p>
</div>
""", unsafe_allow_html=True)

# Barra Lateral Estilizada
with st.sidebar:
    st.markdown("### 🎓 Perfil Activo")
    
    if usr_act == "admin":
        st.markdown("""
        <div class="sidebar-profile-card">
            <div class="sidebar-profile-title">MODO DOCENTE / AUDITOR</div>
            <div class="sidebar-profile-name">Profesor / Administrador</div>
            <div class="sidebar-profile-meta">Supervisión multi-escuela y control de avances</div>
        </div>
        """, unsafe_allow_html=True)
        
        lista_alumnos = obtener_todos_usuarios()
        if lista_alumnos:
            escuelas_registradas = ["Todas las Escuelas"] + sorted(list(set([u[2] for u in lista_alumnos])))
            filtro_esc_sb = st.selectbox("🏫 Filtrar por Escuela:", escuelas_registradas)
            
            alumnos_filtrados = [u for u in lista_alumnos if filtro_esc_sb == "Todas las Escuelas" or u[2] == filtro_esc_sb]
            
            if alumnos_filtrados:
                mapa_alumnos = {f"{u[1]} ({u[0]}) - {u[3]}": u[0] for u in alumnos_filtrados}
                opciones_keys = list(mapa_alumnos.keys())
                
                def al_cambiar_alumno_supervisado():
                    sel_key = st.session_state["sb_supervisar_alumno"]
                    user_target = mapa_alumnos[sel_key]
                    st.session_state["alumno_supervisado"] = user_target
                    estado_sup = cargar_estado_db(user_target)
                    datos_sup = obtener_datos_usuario(user_target)
                    if estado_sup:
                        st.session_state.alumno_nombre = estado_sup.get("alumno_nombre", datos_sup[1] if datos_sup else "")
                        st.session_state.alumno_escuela = estado_sup.get("alumno_escuela", datos_sup[2] if datos_sup else "")
                        st.session_state.alumno_curso = estado_sup.get("alumno_curso", datos_sup[3] if datos_sup else "")
                        st.session_state.plan_cuentas = estado_sup.get("plan_cuentas", [])
                        st.session_state.padron_terceros = estado_sup.get("padron_terceros", [])
                        st.session_state.padron_articulos = estado_sup.get("padron_articulos", [])
                        st.session_state.libro_diario = estado_sup.get("libro_diario", [])
                        st.session_state.submayores = estado_sup.get("submayores", {})
                        recalcular_submayores()
                    else:
                        st.session_state.alumno_nombre = "Sin Datos"
                        st.session_state.alumno_escuela = ""
                        st.session_state.alumno_curso = ""
                        st.session_state.plan_cuentas = []
                        st.session_state.padron_terceros = []
                        st.session_state.padron_articulos = []
                        st.session_state.libro_diario = []
                        st.session_state.submayores = {}

                if "sb_supervisar_alumno" not in st.session_state or st.session_state["sb_supervisar_alumno"] not in opciones_keys:
                    st.session_state["sb_supervisar_alumno"] = opciones_keys[0]
                    al_cambiar_alumno_supervisado()

                st.selectbox(
                    "👁️ Supervisar Alumno:",
                    options=opciones_keys,
                    key="sb_supervisar_alumno",
                    on_change=al_cambiar_alumno_supervisado
                )

                st.info(
                    f"**Alumno:** {st.session_state.alumno_nombre}\n\n"
                    f"**Escuela:** {st.session_state.alumno_escuela}\n\n"
                    f"**Curso:** {st.session_state.alumno_curso}"
                )
            else:
                st.warning("No hay alumnos en la escuela seleccionada.")
        else:
            st.warning("No hay alumnos registrados aún.")
    else:
        st.markdown(f"""
        <div class="sidebar-profile-card">
            <div class="sidebar-profile-title">ESTUDIANTE • {usr_act}</div>
            <div class="sidebar-profile-name">{st.session_state.get('alumno_nombre', '')}</div>
            <div class="sidebar-profile-meta">
                🏫 {st.session_state.get('alumno_escuela', '')}<br/>
                📘 {st.session_state.get('alumno_curso', '')}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()
    st.markdown("### 🧭 Módulos del Sistema")

    opciones_menu = [
        "⚙️ 1. Padrones y Plan de Cuentas",
        "📝 2. Carga de Asientos (Diario)",
        "📊 3. Libro Mayor y Submayores",
        "📈 4. Ficha de Stock PPP",
        "⚖️ 5. Sumas y Saldos",
        "🔍 6. Prebalance (8 Columnas)",
        "📆 7. Vencimientos y Flujo de Caja"
    ]

    if usr_act == "admin":
        opciones_menu.insert(0, "👨‍🏫 0. Gestión de Alumnos")

    menu = st.radio("Navegación", opciones_menu, label_visibility="collapsed")

    st.divider()
    if usr_act != "admin":
        if st.button("💾 Guardar Avance en Nube", type="primary", use_container_width=True):
            guardar_estado_db(usr_act)
            registrar_log(usr_act, "GUARDAR_AVANCE", "Avance guardado manualmente")
            st.success("¡Avance guardado en la nube!")

    if st.button("🚪 Cerrar Sesión", use_container_width=True):
        if usr_act != "admin":
            guardar_estado_db(usr_act)
        registrar_log(usr_act, "CIERRE_SESION", "Sesión cerrada")
        st.session_state["autenticado"] = False
        st.session_state["usuario"] = ""
        st.rerun()

# ==========================================
# FUNCIONES DE GENERACIÓN DE PDF
# ==========================================

def obtener_encabezado_pdf(styles):
    style_header_label = ParagraphStyle('HLabel', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=9, textColor=colors.HexColor('#1E293B'))
    style_header_right = ParagraphStyle('HRight', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=8, alignment=2, textColor=colors.HexColor('#64748B'))
    fecha_emision = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")

    header_data = [
        [
            Paragraph(f"<b>Estudiante:</b> {st.session_state.get('alumno_nombre', '')}", style_header_label),
            Paragraph(f"<b>Emisión:</b> {fecha_emision}", style_header_right)
        ],
        [
            Paragraph(f"<b>Escuela:</b> {st.session_state.get('alumno_escuela', '')}", style_header_label),
            Paragraph(f"<b>Curso:</b> {st.session_state.get('alumno_curso', '')}", style_header_right)
        ]
    ]

    table_header = Table(header_data, colWidths=[350, 190])
    table_header.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('TOPPADDING', (0,0), (-1,-1), 2),
    ]))

    return [
        table_header,
        Spacer(1, 5),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor('#CBD5E1'), spaceAfter=15)
    ]

def generar_pdf_libro_diario(asientos):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    styles = getSampleStyleSheet()
    
    style_title = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=15, alignment=1, spaceAfter=12)
    style_normal = ParagraphStyle('NormStyle', parent=styles['Normal'], fontName='Helvetica', fontSize=9)
    style_right = ParagraphStyle('RightStyle', parent=styles['Normal'], fontName='Helvetica', fontSize=9, alignment=2)
    style_th = ParagraphStyle('THStyle', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=9, alignment=1, textColor=colors.white)

    elements = []
    elements.extend(obtener_encabezado_pdf(styles))
    elements.append(Paragraph("LIBRO DIARIO GENERAL", style_title))
    elements.append(Spacer(1, 10))

    headers = [
        Paragraph("<b>Fecha / Detalle</b>", style_th),
        Paragraph("<b>Cuenta / Imputación</b>", style_th),
        Paragraph("<b>Debe ($)</b>", style_th),
        Paragraph("<b>Haber ($)</b>", style_th)
    ]
    data = [headers]

    for a in asientos:
        tipo_asiento_tag = f" [{a.get('Tipo_Asiento', 'Normal')}]" if a.get('Tipo_Asiento') == 'Ajuste de Auditoría' else ""
        venc_tag = f"<br/><i>Vencimiento: {a.get('Fecha_Vencimiento')}</i>" if a.get('Fecha_Vencimiento') else ""
        data.append([
            Paragraph(f"<b>Asiento N° {a['Asiento']}</b>{tipo_asiento_tag}<br/>{a['Fecha']}{venc_tag}", style_normal),
            Paragraph(f"<b>Operación:</b> {a['Operación']}", style_normal),
            "", ""
        ])
        for r in a['Renglones']:
            debe_str = f"${r['Monto']:,.2f}" if r['Tipo'] == "Debe" else ""
            haber_str = f"${r['Monto']:,.2f}" if r['Tipo'] == "Haber" else ""
            cuenta_fmt = f"<b>{r['Cuenta']}</b>" if r['Tipo'] == "Debe" else f"&nbsp;&nbsp;&nbsp;&nbsp;a <b>{r['Cuenta']}</b>"
            
            data.append([
                "",
                Paragraph(cuenta_fmt, style_normal),
                Paragraph(debe_str, style_right),
                Paragraph(haber_str, style_right)
            ])
            
        tercero_str = f" | Tercero: {a['Tercero']}" if a['Tercero'] != "N/A" else ""
        data.append([
            "",
            Paragraph(f"<i>Según: {a['Concepto']}{tercero_str}</i>", style_normal),
            "", ""
        ])

    table = Table(data, colWidths=[100, 270, 90, 90])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E293B')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('TOPPADDING', (0,0), (-1,-1), 4),
    ]))

    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer

def generar_pdf_tabla_generica(titulo, df, orientacion="portrait"):
    buffer = io.BytesIO()
    pagesize = landscape(letter) if orientacion == "landscape" else letter
    doc = SimpleDocTemplate(buffer, pagesize=pagesize, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    styles = getSampleStyleSheet()
    
    style_title = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=14, alignment=1, spaceAfter=12)
    style_cell = ParagraphStyle('Cell', parent=styles['Normal'], fontName='Helvetica', fontSize=7)
    style_header = ParagraphStyle('Header', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=8, alignment=1, textColor=colors.white)

    elements = []
    elements.extend(obtener_encabezado_pdf(styles))
    elements.append(Paragraph(f"<b>{titulo.upper()}</b>", style_title))
    elements.append(Spacer(1, 10))

    if isinstance(df.columns, pd.MultiIndex):
        headers = [Paragraph(f"<b>{col[1] if col[1] else col[0]}</b>", style_header) for col in df.columns]
    else:
        headers = [Paragraph(f"<b>{col}</b>", style_header) for col in df.columns]
    table_data = [headers]

    for _, row in df.iterrows():
        row_data = []
        for val in row:
            if isinstance(val, (float, int)):
                val_str = f"${val:,.2f}" if isinstance(val, float) else str(val)
            else:
                val_str = str(val) if pd.notnull(val) else ""
            row_data.append(Paragraph(val_str, style_cell))
        table_data.append(row_data)

    table = Table(table_data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0F172A')),
        ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#94A3B8')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))

    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer

# ==========================================
# VISTAS DE MÓDULOS
# ==========================================

if menu == "👨‍🏫 0. Gestión de Alumnos":
    st.header("👨‍🏫 Panel de Control Docente y Administración")
    
    tab_alum, tab_resumen, tab_modelo, tab_logs = st.tabs([
        "👥 Lista de Alumnos",
        "📊 Avance y Desvíos por Alumno",
        "🎯 Caso Modelo (Saldos Esperados)",
        "📋 Auditoría / Logs"
    ])

    with tab_alum:
        usuarios_list = obtener_todos_usuarios()
        if usuarios_list:
            df_u = pd.DataFrame(usuarios_list, columns=["Usuario / DNI", "Nombre Completo del Alumno", "Escuela / Institución", "Curso / División"])
            
            k1, k2, k3 = st.columns(3)
            k1.metric("Total Estudiantes", len(df_u))
            k2.metric("Escuelas Activas", df_u["Escuela / Institución"].nunique())
            k3.metric("Cursos / Divisiones", df_u["Curso / División"].nunique())
            st.write("")

            col_f1, col_f2 = st.columns(2)
            filtro_esc_tbl = col_f1.selectbox("Filtrar lista por Escuela", ["Todas"] + sorted(list(df_u["Escuela / Institución"].unique())), key="filt_esc_adm")
            filtro_cur_tbl = col_f2.selectbox("Filtrar lista por Curso", ["Todos"] + sorted(list(df_u["Curso / División"].unique())), key="filt_cur_adm")
            
            df_u_filtrado = df_u.copy()
            if filtro_esc_tbl != "Todas":
                df_u_filtrado = df_u_filtrado[df_u_filtrado["Escuela / Institución"] == filtro_esc_tbl]
            if filtro_cur_tbl != "Todos":
                df_u_filtrado = df_u_filtrado[df_u_filtrado["Curso / División"] == filtro_cur_tbl]
                
            st.dataframe(df_u_filtrado, use_container_width=True, hide_index=True)
            
            st.divider()
            col_adm1, col_adm2, col_adm3, col_adm4 = st.columns(4)
            
            with col_adm1:
                st.markdown("##### ✏️ Editar Datos")
                user_edit = st.selectbox("Seleccionar Usuario", [u[0] for u in usuarios_list], key="sel_edit_adm")
                u_datos = obtener_datos_usuario(user_edit)
                if u_datos:
                    with st.form("form_edit_user"):
                        nuevo_nombre = st.text_input("Nombre Completo", value=u_datos[1])
                        idx_esc = ESCUELAS_DISPONIBLES.index(u_datos[2]) if u_datos[2] in ESCUELAS_DISPONIBLES else len(ESCUELAS_DISPONIBLES) - 1
                        nueva_escuela_sel = st.selectbox("Escuela", ESCUELAS_DISPONIBLES, index=idx_esc)
                        nueva_escuela_txt = st.text_input("Nombre Escuela (si es Otra)", value=u_datos[2] if idx_esc == len(ESCUELAS_DISPONIBLES) - 1 else "")
                        nuevo_curso = st.text_input("Curso / División", value=u_datos[3])
                        if st.form_submit_button("Guardar Cambios", type="primary", use_container_width=True):
                            esc_guardar = nueva_escuela_txt.strip() if nueva_escuela_sel == "Otra Institución" else nueva_escuela_sel
                            if nuevo_nombre.strip() and esc_guardar and nuevo_curso.strip():
                                admin_actualizar_usuario(user_edit, nuevo_nombre.strip(), esc_guardar, nuevo_curso.strip())
                                st.success(f"Datos de '{user_edit}' actualizados.")
                                st.rerun()
                            else:
                                st.error("Los campos no pueden estar vacíos.")
            
            with col_adm2:
                st.markdown("##### 🔑 Cambiar Clave")
                user_reset = st.selectbox("Seleccionar Alumno", [u[0] for u in usuarios_list], key="sel_reset_adm")
                pass_nueva = st.text_input("Nueva Contraseña", type="password", key="pass_reset_adm")
                if st.button("Actualizar Contraseña", type="primary", use_container_width=True):
                    if pass_nueva.strip():
                        admin_reset_password(user_reset, pass_nueva.strip())
                        st.success(f"Contraseña de '{user_reset}' actualizada.")
                    else:
                        st.error("Ingresa una contraseña válida.")

            with col_adm3:
                st.markdown("##### 🔄 Reiniciar Asientos")
                user_res_ast = st.selectbox("Seleccionar Alumno", [u[0] for u in usuarios_list], key="sel_res_ast_adm")
                if st.button("Blanquear Asientos", type="secondary", use_container_width=True):
                    admin_reiniciar_asientos_usuario(user_res_ast)
                    st.success(f"Asientos de '{user_res_ast}' reiniciados.")
                    st.rerun()

            with col_adm4:
                st.markdown("##### 🗑️ Eliminar Usuario")
                user_del = st.selectbox("Seleccionar Alumno", [u[0] for u in usuarios_list], key="sel_del_adm")
                if st.button("Eliminar Definitivamente", use_container_width=True):
                    eliminar_usuario(user_del)
                    st.warning(f"Usuario '{user_del}' eliminado.")
                    st.rerun()
        else:
            st.info("Aún no hay alumnos registrados en la base de datos.")

    with tab_resumen:
        st.subheader("📊 Tablero de Avance y Desvíos vs. Caso Modelo")
        usuarios_list = obtener_todos_usuarios()
        modelo_actual = cargar_caso_modelo_db()
        
        if usuarios_list:
            c_m1, c_m2, c_m3, c_m4, c_m5 = st.columns(5)
            c_m1.metric("Práctico Modelo", modelo_actual.get("nombre_practico", "Sin nombre"))
            c_m2.metric("Asientos Esperados", int(modelo_actual.get("asientos_esperados", 0)))
            c_m3.metric("Activo Esperado", f"${modelo_actual.get('activo_esperado', 0.0):,.2f}")
            c_m4.metric("Pasivo Esperado", f"${modelo_actual.get('pasivo_esperado', 0.0):,.2f}")
            c_m5.metric("PN / Resultado Esp.", f"${modelo_actual.get('pn_esperado', 0.0):,.2f} / ${modelo_actual.get('resultado_esperado', 0.0):,.2f}")
            st.write("")

            col_f_av1, col_f_av2, col_f_av3 = st.columns(3)
            escuelas_av = ["Todas"] + sorted(list(set(u[2] for u in usuarios_list)))
            cursos_av = ["Todos"] + sorted(list(set(u[3] for u in usuarios_list)))
            
            sel_esc_av = col_f_av1.selectbox("Filtrar por Escuela", escuelas_av, key="av_esc_sel")
            sel_cur_av = col_f_av2.selectbox("Filtrar por Curso", cursos_av, key="av_cur_sel")
            criterio_cierre = col_f_av3.selectbox("Base de Cálculo", ["Post-Ajuste (Final)", "Pre-Ajuste (Sin Ajustes)"], key="av_base_sel")
            usar_post = (criterio_cierre == "Post-Ajuste (Final)")

            tol = float(modelo_actual.get("tolerancia_pesos", 1.0))
            ast_esp = int(modelo_actual.get("asientos_esperados", 0))
            act_esp = float(modelo_actual.get("activo_esperado", 0.0))
            pas_esp = float(modelo_actual.get("pasivo_esperado", 0.0))
            pn_esp = float(modelo_actual.get("pn_esperado", 0.0))
            res_esp = float(modelo_actual.get("resultado_esperado", 0.0))

            filas_avance = []
            detalle_por_alumno = {}

            for u_code, u_nom, u_esc, u_cur in usuarios_list:
                if sel_esc_av != "Todas" and u_esc != sel_esc_av:
                    continue
                if sel_cur_av != "Todos" and u_cur != sel_cur_av:
                    continue

                est = cargar_estado_db(u_code)
                m = calcular_metricas_estado_alumno(est)
                detalle_por_alumno[u_code] = {"nombre": u_nom, "escuela": u_esc, "curso": u_cur, "metricas": m}

                act_val = m["activo_post"] if usar_post else m["activo_pre"]
                pas_val = m["pasivo_post"] if usar_post else m["pasivo_pre"]
                pn_val = m["pn_total_post"] if usar_post else m["pn_total_pre"]
                res_val = m["resultado_post"] if usar_post else m["resultado_pre"]

                desv_ast = m["cant_asientos"] - ast_esp
                desv_act = act_val - act_esp
                desv_pas = pas_val - pas_esp
                desv_pn = pn_val - pn_esp
                desv_res = res_val - res_esp

                # Diagnóstico rápido de desvíos
                alertas = []
                if ast_esp > 0 and desv_ast != 0:
                    alertas.append(f"Asientos ({desv_ast:+d})")
                if abs(desv_act) > tol:
                    alertas.append(f"Activo ({desv_act:+,.0f})")
                if abs(desv_pas) > tol:
                    alertas.append(f"Pasivo ({desv_pas:+,.0f})")
                if abs(desv_pn) > tol:
                    alertas.append(f"PN ({desv_pn:+,.0f})")
                if abs(desv_res) > tol:
                    alertas.append(f"Resultado ({desv_res:+,.0f})")

                estado_diag = "✅ Coincide" if not alertas else ("⚠️ Desvío: " + ", ".join(alertas))

                filas_avance.append({
                    "Usuario / DNI": u_code,
                    "Alumno": u_nom,
                    "Curso": u_cur,
                    "Asientos": m["cant_asientos"],
                    "Desv. Asientos": desv_ast,
                    "Activo ($)": act_val,
                    "Desv. Activo ($)": desv_act,
                    "Pasivo ($)": pas_val,
                    "Desv. Pasivo ($)": desv_pas,
                    "PN Total ($)": pn_val,
                    "Desv. PN ($)": desv_pn,
                    "Resultado ($)": res_val,
                    "Desv. Resultado ($)": desv_res,
                    "Diagnóstico": estado_diag
                })

            if filas_avance:
                df_av = pd.DataFrame(filas_avance)
                st.dataframe(
                    df_av.style.format({
                        "Asientos": "{:d}",
                        "Desv. Asientos": "{:+d}",
                        "Activo ($)": "${:,.2f}",
                        "Desv. Activo ($)": "${:+,.2f}",
                        "Pasivo ($)": "${:,.2f}",
                        "Desv. Pasivo ($)": "${:+,.2f}",
                        "PN Total ($)": "${:,.2f}",
                        "Desv. PN ($)": "${:+,.2f}",
                        "Resultado ($)": "${:,.2f}",
                        "Desv. Resultado ($)": "${:+,.2f}"
                    }),
                    use_container_width=True,
                    hide_index=True
                )

                st.divider()
                st.markdown("##### 🔍 Inspección Detallada de Desvíos por Alumno")
                mapa_sel_det = {f"{d['nombre']} ({cod}) - {d['curso']}": cod for cod, d in detalle_por_alumno.items()}
                alum_det_key = st.selectbox("Seleccionar Alumno para ver detalle de desvíos", list(mapa_sel_det.keys()), key="sel_alum_desv_det")
                cod_det = mapa_sel_det[alum_det_key]
                info_det = detalle_por_alumno[cod_det]
                m_det = info_det["metricas"]

                act_d = m_det["activo_post"] if usar_post else m_det["activo_pre"]
                pas_d = m_det["pasivo_post"] if usar_post else m_det["pasivo_pre"]
                pn_d = m_det["pn_total_post"] if usar_post else m_det["pn_total_pre"]
                res_d = m_det["resultado_post"] if usar_post else m_det["resultado_pre"]

                df_comp_rubros = pd.DataFrame([
                    {"Rubro / Indicador": "Cantidad de Asientos", "Esperado": float(ast_esp), "Registrado": float(m_det["cant_asientos"]), "Desvío": float(m_det["cant_asientos"] - ast_esp)},
                    {"Rubro / Indicador": "Total Activo ($)", "Esperado": act_esp, "Registrado": act_d, "Desvío": act_d - act_esp},
                    {"Rubro / Indicador": "Total Pasivo ($)", "Esperado": pas_esp, "Registrado": pas_d, "Desvío": pas_d - pas_esp},
                    {"Rubro / Indicador": "Patrimonio Neto Total ($)", "Esperado": pn_esp, "Registrado": pn_d, "Desvío": pn_d - pn_esp},
                    {"Rubro / Indicador": "Resultado del Período ($)", "Esperado": res_esp, "Registrado": res_d, "Desvío": res_d - res_esp},
                ])

                st.dataframe(
                    df_comp_rubros.style.format({
                        "Esperado": "${:,.2f}",
                        "Registrado": "${:,.2f}",
                        "Desvío": "${:+,.2f}"
                    }),
                    use_container_width=True,
                    hide_index=True
                )

                # Si el docente cargó saldos esperados por cuenta individual, mostramos el comparativo cuenta a cuenta
                ctas_esp = modelo_actual.get("saldos_cuentas_esperados", {})
                if ctas_esp:
                    st.markdown("###### 📌 Comparativo Cuenta por Cuenta (Saldos Esperados vs. Alumno)")
                    filas_ctas = []
                    todas_ctas = sorted(list(set(list(ctas_esp.keys()) + list(m_det["por_cuenta_post"].keys()))))
                    for cta_n in todas_ctas:
                        esp_c = float(ctas_esp.get(cta_n, 0.0))
                        reg_c = float(m_det["por_cuenta_post"].get(cta_n, 0.0))
                        desv_c = reg_c - esp_c
                        if abs(esp_c) > 0 or abs(reg_c) > 0:
                            filas_ctas.append({
                                "Cuenta": cta_n,
                                "Saldo Esperado ($)": esp_c,
                                "Saldo Alumno ($)": reg_c,
                                "Desvío ($)": desv_c,
                                "Estado": "✅ OK" if abs(desv_c) <= tol else "⚠️ Revisar"
                            })
                    if filas_ctas:
                        df_ctas_comp = pd.DataFrame(filas_ctas)
                        st.dataframe(
                            df_ctas_comp.style.format({
                                "Saldo Esperado ($)": "${:,.2f}",
                                "Saldo Alumno ($)": "${:,.2f}",
                                "Desvío ($)": "${:+,.2f}"
                            }),
                            use_container_width=True,
                            hide_index=True
                        )
            else:
                st.info("No hay alumnos que coincidan con los filtros seleccionados.")
        else:
            st.info("No hay alumnos registrados.")

    with tab_modelo:
        st.subheader("🎯 Definir Valores Esperados del Práctico (Caso Modelo)")
        st.write("Carga los valores esperados para que el tablero calcule automáticamente los desvíos de cada alumno.")

        modelo_vig = cargar_caso_modelo_db()
        usuarios_list = obtener_todos_usuarios()

        # Opción rápida: tomar valores de un alumno de referencia para autocompletar el formulario
        if usuarios_list:
            col_ref1, col_ref2 = st.columns([3, 1.2])
            mapa_ref = {f"{u[1]} ({u[0]})": u[0] for u in usuarios_list}
            sel_ref_key = col_ref1.selectbox("Autocompletar desde un alumno de referencia (opcional):", list(mapa_ref.keys()), key="sel_ref_modelo")
            if col_ref2.button("📥 Copiar Valores", use_container_width=True):
                est_ref = cargar_estado_db(mapa_ref[sel_ref_key])
                m_ref = calcular_metricas_estado_alumno(est_ref)
                st.session_state["mod_nom_prac"] = f"Base {mapa_ref[sel_ref_key]}"
                st.session_state["mod_ast_esp"] = int(m_ref["cant_asientos"])
                st.session_state["mod_act_esp"] = float(m_ref["activo_post"])
                st.session_state["mod_pas_esp"] = float(m_ref["pasivo_post"])
                st.session_state["mod_pn_esp"] = float(m_ref["pn_total_post"])
                st.session_state["mod_res_esp"] = float(m_ref["resultado_post"])
                st.session_state["mod_ctas_esp"] = m_ref["por_cuenta_post"]
                st.rerun()

        if "mod_ctas_esp" not in st.session_state:
            st.session_state["mod_ctas_esp"] = modelo_vig.get("saldos_cuentas_esperados", {})

        with st.form("form_caso_modelo_docente"):
            col_m1, col_m2 = st.columns([2.5, 1.5])
            nom_prac = col_m1.text_input("Nombre del Práctico / Evaluación", value=st.session_state.get("mod_nom_prac", modelo_vig.get("nombre_practico", "Práctico Integrador General")))
            tol_pesos = col_m2.number_input("Tolerancia de Desvío ($)", min_value=0.0, step=1.0, value=float(modelo_vig.get("tolerancia_pesos", 1.0)))

            col_v1, col_v2, col_v3 = st.columns(3)
            ast_esp_in = col_v1.number_input("Cantidad de Asientos Esperados", min_value=0, step=1, value=int(st.session_state.get("mod_ast_esp", modelo_vig.get("asientos_esperados", 0))))
            act_esp_in = col_v2.number_input("Total Activo Esperado ($)", step=100.0, format="%.2f", value=float(st.session_state.get("mod_act_esp", modelo_vig.get("activo_esperado", 0.0))))
            pas_esp_in = col_v3.number_input("Total Pasivo Esperado ($)", step=100.0, format="%.2f", value=float(st.session_state.get("mod_pas_esp", modelo_vig.get("pasivo_esperado", 0.0))))

            col_v4, col_v5, _ = st.columns(3)
            pn_esp_in = col_v4.number_input("Patrimonio Neto Total Esperado ($)", step=100.0, format="%.2f", value=float(st.session_state.get("mod_pn_esp", modelo_vig.get("pn_esperado", 0.0))))
            res_esp_in = col_v5.number_input("Resultado del Período Esperado ($)", step=100.0, format="%.2f", value=float(st.session_state.get("mod_res_esp", modelo_vig.get("resultado_esperado", 0.0))))

            st.markdown("##### 📌 Saldos Esperados por Cuenta (Opcional)")
            st.caption("Convención: saldo deudor en positivo (+), saldo acreedor en negativo (-).")
            ctas_base_list = st.session_state.get("plan_cuentas", []) or [
                "1.1.01 Caja", "1.1.02 Banco Nación c/c", "1.2.01 Deudores por Ventas (Clientes)",
                "1.3.01 Mercaderías (Stock)", "2.1.01 Proveedores", "3.1.01 Capital Social",
                "4.1.01 Ventas", "5.1.01 Costo de Mercaderías Vendidas (CMV)"
            ]
            ctas_prev = st.session_state.get("mod_ctas_esp", {})
            df_ctas_init = pd.DataFrame([
                {"Cuenta": c, "Saldo Esperado ($)": float(ctas_prev.get(c, 0.0))}
                for c in ctas_base_list
            ])
            edited_ctas_esp = st.data_editor(
                df_ctas_init,
                num_rows="dynamic",
                use_container_width=True,
                hide_index=True,
                key="editor_saldos_cuentas_modelo"
            )

            if st.form_submit_button("💾 Guardar Caso Modelo", type="primary", use_container_width=True):
                dict_ctas_guardar = {}
                if edited_ctas_esp is not None and not edited_ctas_esp.empty:
                    for _, row_c in edited_ctas_esp.iterrows():
                        c_nombre = str(row_c.get("Cuenta", "")).strip()
                        val_c = float(row_c.get("Saldo Esperado ($)", 0.0) or 0.0)
                        if c_nombre and abs(val_c) > 0:
                            dict_ctas_guardar[c_nombre] = val_c

                nuevo_modelo = {
                    "nombre_practico": nom_prac.strip() or "Práctico Integrador General",
                    "asientos_esperados": int(ast_esp_in),
                    "activo_esperado": float(act_esp_in),
                    "pasivo_esperado": float(pas_esp_in),
                    "pn_esperado": float(pn_esp_in),
                    "resultado_esperado": float(res_esp_in),
                    "tolerancia_pesos": float(tol_pesos),
                    "saldos_cuentas_esperados": dict_ctas_guardar
                }
                ok_mod, err_mod = guardar_caso_modelo_db(nuevo_modelo)
                if ok_mod:
                    st.session_state["mod_ctas_esp"] = dict_ctas_guardar
                    st.success("¡Caso Modelo guardado correctamente! Ya puedes ver los desvíos en la pestaña 'Avance y Desvíos por Alumno'.")
                    st.rerun()
                else:
                    st.error(f"No se pudo guardar el Caso Modelo en Supabase. Detalle: {err_mod}")

    with tab_logs:
        st.subheader("📋 Historial Reciente de Actividades y Registros")
        logs = obtener_logs_auditoria()
        if logs:
            df_logs = pd.DataFrame(logs)
            st.dataframe(df_logs, use_container_width=True, hide_index=True)
        else:
            st.info("No hay registros de actividad almacenados.")

elif menu == "⚙️ 1. Padrones y Plan de Cuentas":
    st.header("⚙️ Configuración Inicial: Padrones, Inventario y Cuentas")
    
    tab_padron, tab_articulos, tab_cuentas = st.tabs([
        "👥 Padrón de Clientes / Proveedores", 
        "📦 Inventario (Artículos)", 
        "📑 Plan de Cuentas"
    ])

    with tab_padron:
        st.subheader("Alta de Cliente o Proveedor")
        with st.form("form_tercero", clear_on_submit=True):
            col_t1, col_t2 = st.columns(2)
            tipo_tercero = col_t1.selectbox("Tipo de Entidad", ["Cliente", "Proveedor"])
            nombre = col_t2.text_input("Razón Social / Nombre", placeholder="Ej: Distribuidora Tucumán S.R.L.")

            col_t3, col_t4, col_t5 = st.columns(3)
            cuit = col_t3.text_input("CUIT / DNI", placeholder="20-30405060-7")
            domicilio = col_t4.text_input("Domicilio Comercial", placeholder="Ej: Av. San Martín 450")
            condicion_pago = col_t5.selectbox("Condición Habitual", [
                "Contado / Efectivo",
                "Cuenta Corriente 30 días",
                "Cuenta Corriente 60 días",
                "Transferencia Bancaria"
            ])

            if st.form_submit_button("Guardar en Padrón", type="primary"):
                if not nombre or not cuit:
                    st.error("El nombre y el CUIT son obligatorios.")
                else:
                    st.session_state.padron_terceros.append({
                        "Tipo": tipo_tercero,
                        "Nombre": nombre,
                        "CUIT": cuit,
                        "Domicilio": domicilio,
                        "Condicion": condicion_pago
                    })
                    guardar_estado_db(usr_act)
                    registrar_log(usr_act, "ALTA_PADRON", f"Alta de {tipo_tercero}: {nombre}")
                    st.success(f"{tipo_tercero} '{nombre}' registrado correctamente.")

        st.subheader("📋 Padrón Registrado")
        if st.session_state.get("padron_terceros"):
            st.dataframe(pd.DataFrame(st.session_state.padron_terceros), use_container_width=True, hide_index=True)
            
            st.divider()
            col_ep1, col_ep2 = st.columns(2)
            
            with col_ep1:
                st.markdown("##### ✏️ Editar Entidad del Padrón")
                nombres_padr = [t["Nombre"] for t in st.session_state.padron_terceros]
                sel_edit_ter = st.selectbox("Seleccionar Entidad a Editar", nombres_padr, key="sel_edit_padr")
                idx_ter = nombres_padr.index(sel_edit_ter)
                ent_act = st.session_state.padron_terceros[idx_ter]
                
                with st.form("form_edit_tercero"):
                    e_tipo = st.selectbox("Tipo", ["Cliente", "Proveedor"], index=0 if ent_act["Tipo"] == "Cliente" else 1)
                    e_nom = st.text_input("Nombre / Razón Social", value=ent_act["Nombre"])
                    e_cuit = st.text_input("CUIT / DNI", value=ent_act["CUIT"])
                    e_dom = st.text_input("Domicilio", value=ent_act["Domicilio"])
                    e_cond = st.text_input("Condición Habitual", value=ent_act["Condicion"])
                    
                    if st.form_submit_button("Guardar Cambios en Padrón", type="primary"):
                        st.session_state.padron_terceros[idx_ter] = {
                            "Tipo": e_tipo, "Nombre": e_nom, "CUIT": e_cuit,
                            "Domicilio": e_dom, "Condicion": e_cond
                        }
                        guardar_estado_db(usr_act)
                        registrar_log(usr_act, "EDITAR_PADRON", f"Edición de entidad: {e_nom}")
                        st.success("Entidad actualizada correctamente.")
                        st.rerun()

            with col_ep2:
                st.markdown("##### 🗑️ Eliminar Entidad del Padrón")
                sel_del_ter = st.selectbox("Seleccionar Entidad a Eliminar", nombres_padr, key="sel_del_padr")
                if st.button("Eliminar del Padrón"):
                    idx_d = nombres_padr.index(sel_del_ter)
                    st.session_state.padron_terceros.pop(idx_d)
                    guardar_estado_db(usr_act)
                    registrar_log(usr_act, "ELIMINAR_PADRON", f"Eliminación de entidad: {sel_del_ter}")
                    st.warning(f"Entidad '{sel_del_ter}' eliminada.")
                    st.rerun()
        else:
            st.info("Aún no hay clientes o proveedores registrados.")

    with tab_articulos:
        st.subheader("Alta de Artículo de Inventario")
        with st.form("form_articulo", clear_on_submit=True):
            col_a1, col_a2, col_a3 = st.columns([1, 2, 1])
            cod_art = col_a1.text_input("Código de Artículo", placeholder="Ej: ART-001")
            nom_art = col_a2.text_input("Descripción / Nombre del Artículo", placeholder="Ej: Resma A4 75g")
            um_art = col_a3.selectbox("Unidad de Medida", ["Unidades", "Kilos", "Litros", "Metros", "Cajas", "Packs"])

            if st.form_submit_button("Guardar Artículo", type="primary"):
                if not nom_art:
                    st.error("El nombre del artículo es obligatorio.")
                else:
                    nombres_existentes = [a["Nombre"] for a in st.session_state.get("padron_articulos", [])]
                    if nom_art in nombres_existentes:
                        st.warning(f"El artículo '{nom_art}' ya se encuentra registrado.")
                    else:
                        st.session_state.padron_articulos.append({
                            "Código": cod_art if cod_art else "S/C",
                            "Nombre": nom_art,
                            "Unidad": um_art
                        })
                        guardar_estado_db(usr_act)
                        registrar_log(usr_act, "ALTA_ARTICULO", f"Nuevo artículo: {nom_art}")
                        st.success(f"Artículo '{nom_art}' registrado en el inventario.")

        st.subheader("📋 Catálogo de Artículos Registrados")
        if st.session_state.get("padron_articulos"):
            st.dataframe(pd.DataFrame(st.session_state.padron_articulos), use_container_width=True, hide_index=True)
            
            st.divider()
            col_ea1, col_ea2 = st.columns(2)
            
            with col_ea1:
                st.markdown("##### ✏️ Editar Artículo")
                nombres_arts = [a["Nombre"] for a in st.session_state.padron_articulos]
                sel_edit_art = st.selectbox("Seleccionar Artículo a Editar", nombres_arts, key="sel_edit_art")
                idx_art = nombres_arts.index(sel_edit_art)
                art_act = st.session_state.padron_articulos[idx_art]
                
                with st.form("form_edit_art"):
                    ea_cod = st.text_input("Código", value=art_act["Código"])
                    ea_nom = st.text_input("Descripción / Nombre", value=art_act["Nombre"])
                    ea_um = st.text_input("Unidad de Medida", value=art_act["Unidad"])
                    
                    if st.form_submit_button("Guardar Cambios en Artículo", type="primary"):
                        st.session_state.padron_articulos[idx_art] = {
                            "Código": ea_cod, "Nombre": ea_nom, "Unidad": ea_um
                        }
                        guardar_estado_db(usr_act)
                        registrar_log(usr_act, "EDITAR_ARTICULO", f"Edición de artículo: {ea_nom}")
                        st.success("Artículo actualizado correctamente.")
                        st.rerun()

            with col_ea2:
                st.markdown("##### 🗑️ Eliminar Artículo")
                sel_del_art = st.selectbox("Seleccionar Artículo a Eliminar", nombres_arts, key="sel_del_art")
                if st.button("Eliminar del Inventario"):
                    idx_da = nombres_arts.index(sel_del_art)
                    st.session_state.padron_articulos.pop(idx_da)
                    guardar_estado_db(usr_act)
                    registrar_log(usr_act, "ELIMINAR_ARTICULO", f"Eliminación de artículo: {sel_del_art}")
                    st.warning(f"Artículo '{sel_del_art}' eliminado.")
                    st.rerun()
        else:
            st.info("Aún no hay artículos registrados en el inventario.")

    with tab_cuentas:
        st.subheader("Agregar Nueva Cuenta Contable")
        with st.form("form_nueva_cuenta", clear_on_submit=True):
            col_c1, col_c2 = st.columns([1, 3])
            codigo = col_c1.text_input("Código de Cuenta", placeholder="Ej: 1.1.03")
            nombre_cuenta = col_c2.text_input("Nombre de la Cuenta", placeholder="Ej: Valores a Depositar")

            if st.form_submit_button("Agregar Cuenta al Plan", type="primary"):
                if not codigo or not nombre_cuenta:
                    st.error("El código y nombre son obligatorios.")
                else:
                    nueva_cuenta_str = f"{codigo} {nombre_cuenta}"
                    if nueva_cuenta_str not in st.session_state.plan_cuentas:
                        st.session_state.plan_cuentas.append(nueva_cuenta_str)
                        st.session_state.plan_cuentas.sort()
                        guardar_estado_db(usr_act)
                        registrar_log(usr_act, "ALTA_CUENTA", f"Nueva cuenta: {nueva_cuenta_str}")
                        st.success(f"Cuenta '{nueva_cuenta_str}' agregada.")

        st.dataframe(pd.DataFrame({"Cuentas Disponibles": st.session_state.get("plan_cuentas", [])}), use_container_width=True, hide_index=True)

        if st.session_state.get("plan_cuentas"):
            st.divider()
            col_ec1, col_ec2 = st.columns(2)
            
            with col_ec1:
                st.markdown("##### ✏️ Editar Nombre o Código de Cuenta")
                sel_edit_cta = st.selectbox("Seleccionar Cuenta a Editar", st.session_state.plan_cuentas, key="sel_edit_cta")
                idx_cta = st.session_state.plan_cuentas.index(sel_edit_cta)
                
                with st.form("form_edit_cuenta"):
                    nueva_cta_val = st.text_input("Nombre / Código Modificado", value=sel_edit_cta)
                    if st.form_submit_button("Guardar Cambios en Cuenta", type="primary"):
                        if nueva_cta_val.strip():
                            st.session_state.plan_cuentas[idx_cta] = nueva_cta_val.strip()
                            st.session_state.plan_cuentas.sort()
                            guardar_estado_db(usr_act)
                            registrar_log(usr_act, "EDITAR_CUENTA", f"Cuenta modificada: {nueva_cta_val.strip()}")
                            st.success("Plan de cuentas actualizado.")
                            st.rerun()

            with col_ec2:
                st.markdown("##### 🗑️ Eliminar Cuenta del Plan")
                sel_del_cta = st.selectbox("Seleccionar Cuenta a Eliminar", st.session_state.plan_cuentas, key="sel_del_cta")
                if st.button("Eliminar Cuenta"):
                    st.session_state.plan_cuentas.remove(sel_del_cta)
                    guardar_estado_db(usr_act)
                    registrar_log(usr_act, "ELIMINAR_CUENTA", f"Cuenta eliminada: {sel_del_cta}")
                    st.warning(f"Cuenta '{sel_del_cta}' eliminada.")
                    st.rerun()

elif menu == "📝 2. Carga de Asientos (Diario)":
    st.header("📝 Registración de Asientos Contables")

    form_suffix = str(st.session_state["asiento_form_id"])

    lista_clientes = [
        t["Nombre"] 
        for t in st.session_state.get("padron_terceros", []) 
        if t.get("Tipo") == "Cliente"
    ]
    
    lista_proveedores = [
        t["Nombre"] 
        for t in st.session_state.get("padron_terceros", []) 
        if t.get("Tipo") == "Proveedor"
    ]
    
    lista_articulos = [
        a["Nombre"] 
        for a in st.session_state.get("padron_articulos", [])
    ]

    st.subheader("📄 Datos del Comprobante y Operación")
    col_op1, col_op2, col_op3, col_op4 = st.columns([1.5, 2, 2, 2.5])
    fecha = col_op1.date_input("Fecha de operación", key=f"f_fecha_{form_suffix}")
    tipo_asiento = col_op2.selectbox("Naturaleza del Asiento", ["Normal (Operativo)", "Ajuste de Auditoría"], key=f"f_tipo_as_{form_suffix}")
    
    tipo_operacion = col_op3.selectbox("Tipo de Operación", [
        "Compra", "Venta", "Devolución de Venta", "Devolución de Compra", 
        "Cobro", "Pago", "Reclasificación de Pago", "Ajuste Contable", "Otra Operación"
    ], key=f"f_tipo_op_{form_suffix}")
    
    concepto = col_op4.text_input("Comprobante / Detalle", placeholder="Ej: Factura A N° 0001-00001234", key=f"f_concepto_{form_suffix}")

    tercero_operacion = "N/A"
    fecha_vencimiento = None
    estado_vencimiento = "Cobrado/Pagado"
    terceros_afectados_asiento = []

    col_v1, col_v2 = st.columns(2)

    if tipo_operacion in ["Venta", "Cobro", "Devolución de Venta"]:
        if lista_clientes:
            tercero_operacion = col_v1.selectbox("Seleccionar Cliente", ["Sin especificar"] + lista_clientes, key=f"sel_cli_{tipo_operacion}_{form_suffix}")
        else:
            st.warning("⚠️ No hay Clientes registrados en el Padrón (Módulo 1).")
            tercero_operacion = "Sin especificar"
            
        if tipo_operacion == "Venta":
            es_credito = col_v2.checkbox("¿Operación a Crédito / Cuenta Corriente?", value=False, key=f"chk_cred_{form_suffix}")
            if es_credito:
                fecha_vencimiento = col_v2.date_input("Fecha de Vencimiento de Cobro", value=fecha + datetime.timedelta(days=30), key=f"f_venc_{form_suffix}")
                estado_vencimiento = "Pendiente"
            else:
                fecha_vencimiento = fecha
                estado_vencimiento = "Cobrado"

    elif tipo_operacion in ["Compra", "Pago", "Devolución de Compra"]:
        if lista_proveedores:
            tercero_operacion = col_v1.selectbox("Seleccionar Proveedor", ["Sin especificar"] + lista_proveedores, key=f"sel_prov_{tipo_operacion}_{form_suffix}")
        else:
            st.warning("⚠️ No hay Proveedores registrados en el Padrón (Módulo 1).")
            tercero_operacion = "Sin especificar"

        if tipo_operacion == "Compra":
            es_credito = col_v2.checkbox("¿Operación a Crédito / Cuenta Corriente?", value=False, key=f"chk_cred_p_{form_suffix}")
            if es_credito:
                fecha_vencimiento = col_v2.date_input("Fecha de Vencimiento de Pago", value=fecha + datetime.timedelta(days=30), key=f"f_venc_p_{form_suffix}")
                estado_vencimiento = "Pendiente"
            else:
                fecha_vencimiento = fecha
                estado_vencimiento = "Pagado"

    elif tipo_operacion == "Reclasificación de Pago":
        st.info("🔄 **Reclasificación Cruzada:** Permite corregir un pago imputado erróneamente a un tercero asignándolo al tercero correcto.")
        col_rc1, col_rc2 = st.columns(2)
        
        tipo_ent_erronea = col_rc1.selectbox("Tipo Entidad Mal Imputada (A corregir)", ["Cliente", "Proveedor"], key=f"tipo_err_{form_suffix}")
        if tipo_ent_erronea == "Cliente":
            ent_erronea = col_rc1.selectbox("Seleccionar Cliente Erróneo", lista_clientes if lista_clientes else ["Ninguno"], key=f"ent_err_c_{form_suffix}")
        else:
            ent_erronea = col_rc1.selectbox("Seleccionar Proveedor Erróneo", lista_proveedores if lista_proveedores else ["Ninguno"], key=f"ent_err_p_{form_suffix}")

        tipo_ent_correcta = col_rc2.selectbox("Tipo Entidad Correcta", ["Cliente", "Proveedor"], key=f"tipo_corr_{form_suffix}")
        if tipo_ent_correcta == "Cliente":
            ent_correcta = col_rc2.selectbox("Seleccionar Cliente Correcto", lista_clientes if lista_clientes else ["Ninguno"], key=f"ent_corr_c_{form_suffix}")
        else:
            ent_correcta = col_rc2.selectbox("Seleccionar Proveedor Correcto", lista_proveedores if lista_proveedores else ["Ninguno"], key=f"ent_corr_p_{form_suffix}")

        tercero_operacion = f"Recl. {ent_erronea} ➔ {ent_correcta}"

    elif tipo_operacion in ["Ajuste Contable", "Otra Operación"]:
        opcion_afectada = col_v1.selectbox("¿A qué tercero/submayor afecta el ajuste?", ["Ninguno / Cuenta General", "Cliente", "Proveedor"], key=f"sel_afect_{form_suffix}")
        if opcion_afectada == "Cliente":
            if lista_clientes:
                tercero_operacion = col_v2.selectbox("Seleccionar Cliente a Ajustar", ["Sin especificar"] + lista_clientes, key=f"sel_cli_aj_{form_suffix}")
            else:
                st.warning("No hay clientes registrados.")
        elif opcion_afectada == "Proveedor":
            if lista_proveedores:
                tercero_operacion = col_v2.selectbox("Seleccionar Proveedor a Ajustar", ["Sin especificar"] + lista_proveedores, key=f"sel_prov_aj_{form_suffix}")
            else:
                st.warning("No hay proveedores registrados.")

    st.divider()
    st.subheader("📥 Imputaciones Contables Multi-Cuenta")

    col_m1, col_m2 = st.columns(2)

    with col_m1:
        st.markdown("##### 1️⃣ Renglones al DEBE")
        df_debe_init = pd.DataFrame([{"Cuenta": st.session_state.plan_cuentas[0] if st.session_state.get("plan_cuentas") else "1.1.01 Caja", "Monto": 0.0}])
        edited_debe = st.data_editor(
            df_debe_init,
            num_rows="dynamic",
            column_config={
                "Cuenta": st.column_config.SelectboxColumn("Cuenta Contable", options=st.session_state.get("plan_cuentas", []), required=True),
                "Monto": st.column_config.NumberColumn("Monto ($)", min_value=0.0, step=100.0, format="$%.2f", required=True)
            },
            key=f"editor_debe_{form_suffix}",
            use_container_width=True
        )

    with col_m2:
        st.markdown("##### 2️⃣ Renglones al HABER")
        df_haber_init = pd.DataFrame([{"Cuenta": st.session_state.plan_cuentas[0] if st.session_state.get("plan_cuentas") else "1.1.01 Caja", "Monto": 0.0}])
        edited_haber = st.data_editor(
            df_haber_init,
            num_rows="dynamic",
            column_config={
                "Cuenta": st.column_config.SelectboxColumn("Cuenta Contable", options=st.session_state.get("plan_cuentas", []), required=True),
                "Monto": st.column_config.NumberColumn("Monto ($)", min_value=0.0, step=100.0, format="$%.2f", required=True)
            },
            key=f"editor_haber_{form_suffix}",
            use_container_width=True
        )

    total_debe = edited_debe["Monto"].sum()
    total_haber = edited_haber["Monto"].sum()

    col_tot1, col_tot2, col_tot3 = st.columns(3)
    col_tot1.metric("Total DEBE", f"${total_debe:,.2f}")
    col_tot2.metric("Total HABER", f"${total_haber:,.2f}")
    diferencia = total_debe - total_haber
    col_tot3.metric("Diferencia Partida Doble", f"${diferencia:,.2f}", delta_color="inverse")

    st.write("")

    with st.form(f"form_confirmacion_asiento_{form_suffix}"):
        st.subheader("📦 Control de Inventario (Opcional)")
        col_st1, col_st2, col_st3, col_st4 = st.columns(4)
        
        mov_stock = col_st1.selectbox("Movimiento de Stock", [
            "Ninguno", 
            "Entrada (Compra)", 
            "Salida (Venta)", 
            "Entrada por Devolución de Venta", 
            "Salida por Devolución de Compra"
        ])
        
        if lista_articulos:
            art_stock = col_st2.selectbox("Seleccionar Artículo", lista_articulos)
        else:
            col_st2.warning("Sin artículos en inventario (Cargar en Módulo 1)")
            art_stock = None

        cant_stock = col_st3.number_input("Cantidad", min_value=0, step=1)
        pu_stock = col_st4.number_input("Precio Unitario ($)", min_value=0.0, step=10.0, help="Precio unitario para compras o devoluciones")

        submitted = st.form_submit_button("✅ Registrar Asiento Contable", type="primary", use_container_width=True)

        if submitted:
            filas_debe = edited_debe[edited_debe["Monto"] > 0].to_dict('records')
            filas_haber = edited_haber[edited_haber["Monto"] > 0].to_dict('records')

            if not filas_debe or not filas_haber:
                st.error("Error: Debe ingresar al menos un movimiento con monto positivo en el Debe y en el Haber.")
            elif abs(total_debe - total_haber) > 0.001:
                st.error(f"Error de Partida Doble: El Total Debe (${total_debe:,.2f}) no coincide con el Total Haber (${total_haber:,.2f}).")
            elif mov_stock != "Ninguno" and not art_stock:
                st.error("Error: Debe seleccionar un artículo del inventario para registrar el movimiento de stock.")
            else:
                num_asiento = len(st.session_state.libro_diario) + 1
                renglones_asiento = []

                for r in filas_debe:
                    renglones_asiento.append({"Tipo": "Debe", "Cuenta": r["Cuenta"], "Monto": float(r["Monto"])})
                for r in filas_haber:
                    renglones_asiento.append({"Tipo": "Haber", "Cuenta": r["Cuenta"], "Monto": float(r["Monto"])})

                if tipo_operacion == "Reclasificación de Pago":
                    monto_reclasif = total_debe
                    terceros_afectados_asiento = [
                        {"Tercero": ent_erronea, "Tipo_Entidad": tipo_ent_erronea, "Monto": monto_reclasif, "Movimiento": "Haber" if tipo_ent_erronea=="Cliente" else "Debe"},
                        {"Tercero": ent_correcta, "Tipo_Entidad": tipo_ent_correcta, "Monto": monto_reclasif, "Movimiento": "Debe" if tipo_ent_correcta=="Cliente" else "Haber"}
                    ]

                asiento_obj = {
                    "Asiento": num_asiento,
                    "Fecha": fecha,
                    "Fecha_Vencimiento": fecha_vencimiento,
                    "Tipo_Asiento": tipo_asiento,
                    "Operación": tipo_operacion,
                    "Concepto": concepto,
                    "Tercero": tercero_operacion,
                    "Terceros_Afectados": terceros_afectados_asiento,
                    "Renglones": renglones_asiento,
                    "Mov_Stock": mov_stock,
                    "Art_Stock": art_stock,
                    "Cant_Stock": cant_stock,
                    "PU_Stock": pu_stock
                }
                
                st.session_state.libro_diario.append(asiento_obj)

                recalcular_submayores()

                guardar_estado_db(usr_act)
                registrar_log(usr_act, "NUEVO_ASIENTO", f"Asiento N° {num_asiento} registrado por total ${total_debe:,.2f}")
                st.session_state["asiento_form_id"] += 1
                st.success(f"Asiento N° {num_asiento} registrado con éxito y submayores sincronizados.")
                st.rerun()

    st.divider()
    col_tit, col_btn, col_reord = st.columns([2.5, 1.2, 1.3])
    col_tit.subheader("📖 Libro Diario General")
    
    if st.session_state.get("libro_diario"):
        pdf_diario = generar_pdf_libro_diario(st.session_state.libro_diario)
        col_btn.download_button(
            label="📄 Exportar Diario (PDF)",
            data=pdf_diario,
            file_name=f"Libro_Diario_{st.session_state.get('alumno_nombre', 'Alumno').replace(' ', '_')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )

        if col_reord.button("🔢 Reordenar y Numerar", help="Ordena cronológicamente los asientos por fecha y asigna números correlativos", use_container_width=True):
            reordenar_y_renumerar_asientos()
            guardar_estado_db(usr_act)
            registrar_log(usr_act, "REORDENAR_ASIENTOS", "Asientos reordenados cronológicamente")
            st.success("¡Asientos reordenados y numerados correctamente!")
            st.rerun()

        for idx, asito in enumerate(st.session_state.libro_diario):
            with st.container():
                es_ajuste_ast = asito.get("Tipo_Asiento") == "Ajuste de Auditoría"
                clase_header = "asiento-header-bar asiento-header-ajuste" if es_ajuste_ast else "asiento-header-bar"
                badge_ajuste = " • 🛠️ Ajuste de Auditoría" if es_ajuste_ast else ""
                venc_str = f" | Vencimiento: {asito['Fecha_Vencimiento']}" if asito.get("Fecha_Vencimiento") else ""
                
                col_ast_h1, col_ast_h2 = st.columns([5.2, 0.8])
                col_ast_h1.markdown(
                    f'<div class="{clase_header}">Asiento N° {asito["Asiento"]} &nbsp;|&nbsp; 📅 {asito["Fecha"]}{badge_ajuste}</div>',
                    unsafe_allow_html=True
                )
                
                with col_ast_h2:
                    with st.popover("🗑️ Borrar", use_container_width=True):
                        st.write(f"¿Confirma eliminar Asiento N° {asito['Asiento']}?")
                        if st.button("Confirmar Eliminación", key=f"btn_del_ast_{idx}", type="primary"):
                            st.session_state.libro_diario.pop(idx)
                            
                            for i_ast, a_obj in enumerate(st.session_state.libro_diario):
                                a_obj["Asiento"] = i_ast + 1
                                
                            recalcular_submayores()
                            guardar_estado_db(usr_act)
                            registrar_log(usr_act, "ELIMINAR_ASIENTO", f"Asiento eliminado N° {asito['Asiento']}")
                            st.success(f"Asiento N° {asito['Asiento']} eliminado y submayores resincronizados.")
                            st.rerun()

                for renglon in asito["Renglones"]:
                    if renglon["Tipo"] == "Debe":
                        col_c, col_d, col_h = st.columns([5, 2, 2])
                        col_c.write(f"**{renglon['Cuenta']}**")
                        col_d.write(f"${renglon['Monto']:,.2f}")
                        col_h.write("")

                for renglon in asito["Renglones"]:
                    if renglon["Tipo"] == "Haber":
                        col_c, col_d, col_h = st.columns([5, 2, 2])
                        col_c.write(f"&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;a **{renglon['Cuenta']}**", unsafe_allow_html=True)
                        col_d.write("")
                        col_h.write(f"${renglon['Monto']:,.2f}")

                tercero_str = f" | Tercero: {asito['Tercero']}" if asito['Tercero'] != "N/A" else ""
                st.caption(f"*Según: {asito['Concepto']}{tercero_str}{venc_str}*")
                st.write("")
    else:
        st.info("Sin asientos registrados.")

elif menu == "📊 3. Libro Mayor y Submayores":
    st.header("📊 Libro Mayor General y Submayores Auxiliares")

    col_m_head, col_m_btn = st.columns([3.5, 1.2])
    if col_m_btn.button("🔄 Recalcular Todo", help="Fuerza un recálculo ordenado de todos los submayores", use_container_width=True):
        recalcular_submayores()
        guardar_estado_db(usr_act)
        st.success("Submayores recalculados con éxito.")
        st.rerun()

    tab_mayor, tab_sub_c, tab_sub_p, tab_sub_stk = st.tabs([
        "📘 Libro Mayor General", "👥 Submayor Clientes", "🏭 Submayor Proveedores", "📦 Stock Físico (Unidades)"
    ])

    with tab_mayor:
        cuenta_sel = st.selectbox("Seleccionar Cuenta", st.session_state.get("plan_cuentas", ["1.1.01 Caja"]))
        if st.session_state.get("libro_diario"):
            renglones_flat = []
            for a in st.session_state.libro_diario:
                for r in a["Renglones"]:
                    if r["Cuenta"] == cuenta_sel:
                        renglones_flat.append({
                            "Asiento": a["Asiento"],
                            "Fecha": a["Fecha"],
                            "Tipo": a.get("Tipo_Asiento", "Normal (Operativo)"),
                            "Operación": a["Operación"],
                            "Concepto": a["Concepto"],
                            "Tercero": a["Tercero"],
                            "Debe": r["Monto"] if r["Tipo"] == "Debe" else 0.0,
                            "Haber": r["Monto"] if r["Tipo"] == "Haber" else 0.0
                        })

            if renglones_flat:
                df_cuenta = pd.DataFrame(renglones_flat)
                t_debe = df_cuenta["Debe"].sum()
                t_haber = df_cuenta["Haber"].sum()

                c1, c2, c3 = st.columns(3)
                c1.metric("Total Debe", f"${t_debe:,.2f}")
                c2.metric("Total Haber", f"${t_haber:,.2f}")
                c3.metric("Saldo Final", f"${t_debe - t_haber:,.2f}")
                st.write("")
                
                pdf_mayor = generar_pdf_tabla_generica(f"LIBRO MAYOR: {cuenta_sel}", df_cuenta)
                st.download_button("📄 Exportar Mayor (PDF)", pdf_mayor, f"Mayor_{cuenta_sel}.pdf", "application/pdf")
                
                st.dataframe(df_cuenta, use_container_width=True, hide_index=True)
            else:
                st.info("Sin movimientos en esta cuenta.")

    with tab_sub_c:
        lista_c = list(set([m["Cliente"] for m in st.session_state.get("submayores", {}).get("Clientes", [])]))
        if lista_c:
            cliente_sel = st.selectbox("Seleccionar Cliente a Visualizar", lista_c)
            movs_cli = [m for m in st.session_state.submayores["Clientes"] if m["Cliente"] == cliente_sel]
            
            df_c = pd.DataFrame(movs_cli)
            
            col_d_c = "Debe (Venta/Cargo)" if "Debe (Venta/Cargo)" in df_c.columns else "Debe (Deuda)"
            col_h_c = "Haber (Cobro/Pago)" if "Haber (Cobro/Pago)" in df_c.columns else "Haber (Pago)"

            df_c["Saldo Acumulado"] = (df_c[col_d_c].fillna(0) - df_c[col_h_c].fillna(0)).cumsum()

            tot_c_debe = df_c[col_d_c].sum()
            tot_c_haber = df_c[col_h_c].sum()
            saldo_c_final = df_c["Saldo Acumulado"].iloc[-1]

            mc1, mc2, mc3 = st.columns(3)
            mc1.metric("Total Ventas / Cargos", f"${tot_c_debe:,.2f}")
            mc2.metric("Total Cobros / Notas Crédito", f"${tot_c_haber:,.2f}")
            mc3.metric("Saldo Pendiente del Cliente", f"${saldo_c_final:,.2f}")
            st.write("")

            pdf_sub_c = generar_pdf_tabla_generica(f"SUBMAYOR DE CLIENTE: {cliente_sel}", df_c)
            st.download_button("📄 Exportar Submayor Cliente (PDF)", pdf_sub_c, f"Submayor_Cliente_{cliente_sel}.pdf", "application/pdf")

            st.dataframe(df_c, use_container_width=True, hide_index=True)
        else:
            st.info("Sin registros en submayor de clientes.")

    with tab_sub_p:
        lista_p = list(set([m["Proveedor"] for m in st.session_state.get("submayores", {}).get("Proveedores", [])]))
        if lista_p:
            prov_sel = st.selectbox("Seleccionar Proveedor a Visualizar", lista_p)
            movs_prov = [m for m in st.session_state.submayores["Proveedores"] if m["Proveedor"] == prov_sel]
            
            df_p = pd.DataFrame(movs_prov)

            col_d_p = "Debe (Pago)" if "Debe (Pago)" in df_p.columns else "Debe (Pago)"
            col_h_p = "Haber (Compra/Deuda)" if "Haber (Compra/Deuda)" in df_p.columns else "Haber (Deuda)"

            df_p["Saldo Acumulado"] = (df_p[col_h_p].fillna(0) - df_p[col_d_p].fillna(0)).cumsum()

            tot_p_debe = df_p[col_d_p].sum()
            tot_p_haber = df_p[col_h_p].sum()
            saldo_p_final = df_p["Saldo Acumulado"].iloc[-1]

            mp1, mp2, mp3 = st.columns(3)
            mp1.metric("Total Pagos / Notas Crédito", f"${tot_p_debe:,.2f}")
            mp2.metric("Total Compras Realizadas", f"${tot_p_haber:,.2f}")
            mp3.metric("Saldo Deuda con Proveedor", f"${saldo_p_final:,.2f}")
            st.write("")

            pdf_sub_p = generar_pdf_tabla_generica(f"SUBMAYOR DE PROVEEDOR: {prov_sel}", df_p)
            st.download_button("📄 Exportar Submayor Proveedor (PDF)", pdf_sub_p, f"Submayor_Proveedor_{prov_sel}.pdf", "application/pdf")

            st.dataframe(df_p, use_container_width=True, hide_index=True)
        else:
            st.info("Sin registros en submayor de proveedores.")

    with tab_sub_stk:
        if st.session_state.get("submayores", {}).get("Stock_Fisico"):
            df_sf = pd.DataFrame(st.session_state.submayores["Stock_Fisico"])
            
            tot_e_sf = df_sf["Entrada"].sum()
            tot_s_sf = df_sf["Salida"].sum()

            ms1, ms2, ms3 = st.columns(3)
            ms1.metric("Total Unidades Entrada", f"{tot_e_sf:,} u.")
            ms2.metric("Total Unidades Salida", f"{tot_s_sf:,} u.")
            ms3.metric("Existencia Física Final", f"{df_sf['Stock Final'].iloc[-1]:,} u.")
            st.write("")
            
            pdf_sub_stk = generar_pdf_tabla_generica("SUBMAYOR DE STOCK FISICO", df_sf)
            st.download_button("📄 Exportar Stock Físico (PDF)", pdf_sub_stk, "Stock_Fisico.pdf", "application/pdf")
            
            st.dataframe(df_sf, use_container_width=True, hide_index=True)
        else:
            st.info("Sin registros de movimientos físicos de stock.")

elif menu == "📈 4. Ficha de Stock PPP":
    st.header("📈 Ficha de Stock Valorizada - Método PPP")

    col_s_head, col_s_btn = st.columns([3.5, 1.2])
    if col_s_btn.button("🔄 Recalcular Stock", help="Recalcula las fichas de stock ordenando los asientos por fecha", use_container_width=True):
        recalcular_submayores()
        guardar_estado_db(usr_act)
        st.success("Fichas de stock recalculadas correctamente.")
        st.rerun()

    fichas = st.session_state.get("submayores", {}).get("Stock_Valorizado", {})

    if fichas:
        art_sel = st.selectbox("Seleccionar Artículo", list(fichas.keys()))
        df_art = pd.DataFrame(fichas[art_sel])

        if not df_art.empty:
            tot_e_cant = df_art["E. Cant"].sum()
            tot_e_monto = df_art["E. Total"].sum()
            tot_s_cant = df_art["S. Cant"].sum()
            tot_s_monto = df_art["S. Total"].sum()
            ultimo_reg = df_art.iloc[-1]

            m1, m2, m3 = st.columns(3)
            m1.metric("Stock Actual Disponible", f"{int(ultimo_reg['Saldo Cantidad'])} u.")
            m2.metric("Precio Promedio Ponderado ($PPP)", f"${ultimo_reg['Saldo PPP']:,.2f}")
            m3.metric("Valor Total Inventario Final", f"${ultimo_reg['Saldo Total']:,.2f}")
            st.write("")

            df_display = df_art.copy()
            
            columnas_multinivel = pd.MultiIndex.from_tuples([
                ("Datos Operación", "Fecha"),
                ("Datos Operación", "Concepto"),
                ("ENTRADAS", "Cant."),
                ("ENTRADAS", "P. Unitario"),
                ("ENTRADAS", "Total"),
                ("SALIDAS", "Cant."),
                ("SALIDAS", "P. Unitario"),
                ("SALIDAS", "Total"),
                ("EXISTENCIAS", "Cant."),
                ("EXISTENCIAS", "$ PPP"),
                ("EXISTENCIAS", "Total Valorizado")
            ])
            
            df_display.columns = columnas_multinivel

            col_f1, col_f2 = st.columns([3, 1.2])
            col_f1.subheader(f"Ficha de Valuación: {art_sel}")

            pdf_ficha = generar_pdf_tabla_generica(f"FICHA DE STOCK PPP: {art_sel}", df_art, orientacion="landscape")
            col_f2.download_button("📄 Exportar Ficha (PDF)", pdf_ficha, f"Ficha_PPP_{art_sel}.pdf", "application/pdf", use_container_width=True)

            st.dataframe(
                df_display.style.format({
                    ("ENTRADAS", "Cant."): "{:,.0f}",
                    ("ENTRADAS", "P. Unitario"): "${:,.2f}",
                    ("ENTRADAS", "Total"): "${:,.2f}",
                    ("SALIDAS", "Cant."): "{:,.0f}",
                    ("SALIDAS", "P. Unitario"): "${:,.2f}",
                    ("SALIDAS", "Total"): "${:,.2f}",
                    ("EXISTENCIAS", "Cant."): "{:,.0f}",
                    ("EXISTENCIAS", "$ PPP"): "${:,.2f}",
                    ("EXISTENCIAS", "Total Valorizado"): "${:,.2f}"
                }),
                use_container_width=True
            )

            st.divider()
            st.markdown("##### 📊 Resumen Acumulado del Artículo")
            
            fcol1, fcol2, fcol3, fcol4 = st.columns(4)
            fcol1.metric("Unidades Entrantes", f"{tot_e_cant:,} u.")
            fcol2.metric("Inversión Entradas", f"${tot_e_monto:,.2f}")
            fcol3.metric("Unidades Salientes", f"{tot_s_cant:,} u.")
            fcol4.metric("CMV Neto", f"${tot_s_monto:,.2f}")
    else:
        st.info("No hay artículos registrados con valuación de stock PPP.")

elif menu == "⚖️ 5. Sumas y Saldos":
    st.header("⚖️ Balance de Comprobación de Sumas y Saldos (Pre-Ajustes)")

    if st.session_state.get("libro_diario"):
        resumen = []

        for cuenta in st.session_state.get("plan_cuentas", []):
            debe = 0.0
            haber = 0.0
            for a in st.session_state.libro_diario:
                if a.get("Tipo_Asiento", "Normal (Operativo)") != "Ajuste de Auditoría":
                    for r in a["Renglones"]:
                        if r["Cuenta"] == cuenta:
                            if r["Tipo"] == "Debe":
                                debe += r["Monto"]
                            else:
                                haber += r["Monto"]

            if debe > 0 or haber > 0:
                resumen.append({
                    "Cuenta": cuenta,
                    "Sumas Debe": debe,
                    "Sumas Haber": haber,
                    "Saldo Deudor": debe - haber if debe > haber else 0.0,
                    "Saldo Acreedor": haber - debe if haber > debe else 0.0
                })

        if resumen:
            df_resumen = pd.DataFrame(resumen)

            tot_s_debe = df_resumen["Sumas Debe"].sum()
            tot_s_haber = df_resumen["Sumas Haber"].sum()
            tot_sal_deu = df_resumen["Saldo Deudor"].sum()
            tot_sal_acr = df_resumen["Saldo Acreedor"].sum()

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total Sumas Debe", f"${tot_s_debe:,.2f}")
            c2.metric("Total Sumas Haber", f"${tot_s_haber:,.2f}")
            c3.metric("Total Saldo Deudor", f"${tot_sal_deu:,.2f}")
            c4.metric("Total Saldo Acreedor", f"${tot_sal_acr:,.2f}")
            st.write("")

            df_resumen_tot = pd.concat([
                df_resumen,
                pd.DataFrame([{
                    "Cuenta": "TOTALES GENERALES",
                    "Sumas Debe": tot_s_debe,
                    "Sumas Haber": tot_s_haber,
                    "Saldo Deudor": tot_sal_deu,
                    "Saldo Acreedor": tot_sal_acr
                }])
            ], ignore_index=True)

            col_b1, col_b2 = st.columns([3, 1.2])
            col_b1.subheader("Balance General de Comprobación")

            pdf_balance = generar_pdf_tabla_generica("BALANCE DE COMPROBACION DE SUMAS Y SALDOS", df_resumen_tot)
            col_b2.download_button("📄 Exportar Balance (PDF)", pdf_balance, "Balance_Sumas_y_Saldos.pdf", "application/pdf", use_container_width=True)

            st.dataframe(
                df_resumen_tot.style.format({
                    "Sumas Debe": "${:,.2f}",
                    "Sumas Haber": "${:,.2f}",
                    "Saldo Deudor": "${:,.2f}",
                    "Saldo Acreedor": "${:,.2f}"
                }),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Sin registros en operaciones ordinarias.")
    else:
        st.info("Sin asientos registrados en el Libro Diario.")

elif menu == "🔍 6. Prebalance (8 Columnas)":
    st.header("🔍 Módulo de Auditoría: Hoja de Trabajo / Balance de 8 Columnas")
    st.write("Visualización sistemática del proceso de ajuste contable y determinación de Saldos Ajustados.")

    if st.session_state.get("libro_diario"):
        filas_prebalance = []

        for cuenta in st.session_state.get("plan_cuentas", []):
            s_debe = 0.0
            s_haber = 0.0
            a_debe = 0.0
            a_haber = 0.0

            for asiento in st.session_state.libro_diario:
                es_ajuste = asiento.get("Tipo_Asiento") == "Ajuste de Auditoría"
                for renglon in asiento["Renglones"]:
                    if renglon["Cuenta"] == cuenta:
                        if not es_ajuste:
                            if renglon["Tipo"] == "Debe":
                                s_debe += renglon["Monto"]
                            else:
                                s_haber += renglon["Monto"]
                        else:
                            if renglon["Tipo"] == "Debe":
                                a_debe += renglon["Monto"]
                            else:
                                a_haber += renglon["Monto"]

            if (s_debe + s_haber + a_debe + a_haber) > 0:
                saldo_orig = s_debe - s_haber
                sal_or_deudor = saldo_orig if saldo_orig > 0 else 0.0
                sal_or_acreedor = abs(saldo_orig) if saldo_orig < 0 else 0.0

                saldo_final = (s_debe + a_debe) - (s_haber + a_haber)
                sal_aj_deudor = saldo_final if saldo_final > 0 else 0.0
                sal_aj_acreedor = abs(saldo_final) if saldo_final < 0 else 0.0

                filas_prebalance.append({
                    "Cuenta": cuenta,
                    "1. Suma Debe": s_debe,
                    "2. Suma Haber": s_haber,
                    "3. Saldo Deudor": sal_or_deudor,
                    "4. Saldo Acreedor": sal_or_acreedor,
                    "5. Ajuste Debe": a_debe,
                    "6. Ajuste Haber": a_haber,
                    "7. Saldo Ajustado Deudor": sal_aj_deudor,
                    "8. Saldo Ajustado Acreedor": sal_aj_acreedor
                })

        if filas_prebalance:
            df_8col = pd.DataFrame(filas_prebalance)

            tot_s_debe = df_8col["1. Suma Debe"].sum()
            tot_s_haber = df_8col["2. Suma Haber"].sum()
            tot_sal_deu = df_8col["3. Saldo Deudor"].sum()
            tot_sal_acr = df_8col["4. Saldo Acreedor"].sum()
            tot_aj_debe = df_8col["5. Ajuste Debe"].sum()
            tot_aj_haber = df_8col["6. Ajuste Haber"].sum()
            tot_aj_sal_deu = df_8col["7. Saldo Ajustado Deudor"].sum()
            tot_aj_sal_acr = df_8col["8. Saldo Ajustado Acreedor"].sum()

            mc1, mc2, mc3, mc4 = st.columns(4)
            mc1.metric("Sumas Originales", f"${tot_s_debe:,.2f}", delta=f"Dif: ${tot_s_debe - tot_s_haber:,.2f}")
            mc2.metric("Saldos Sin Ajuste", f"${tot_sal_deu:,.2f}", delta=f"Dif: ${tot_sal_deu - tot_sal_acr:,.2f}")
            mc3.metric("Total Ajustes", f"${tot_aj_debe:,.2f}", delta=f"Dif: ${tot_aj_debe - tot_aj_haber:,.2f}")
            mc4.metric("Saldos Ajustados", f"${tot_aj_sal_deu:,.2f}", delta=f"Dif: ${tot_aj_sal_deu - tot_aj_sal_acr:,.2f}")
            st.write("")

            df_8col_tot = pd.concat([
                df_8col,
                pd.DataFrame([{
                    "Cuenta": "TOTALES GENERALES",
                    "1. Suma Debe": tot_s_debe,
                    "2. Suma Haber": tot_s_haber,
                    "3. Saldo Deudor": tot_sal_deu,
                    "4. Saldo Acreedor": tot_sal_acr,
                    "5. Ajuste Debe": tot_aj_debe,
                    "6. Ajuste Haber": tot_aj_haber,
                    "7. Saldo Ajustado Deudor": tot_aj_sal_deu,
                    "8. Saldo Ajustado Acreedor": tot_aj_sal_acr
                }])
            ], ignore_index=True)

            col_a1, col_a2 = st.columns([3, 1.2])
            col_a1.subheader("📋 Prebalance de 8 Columnas")

            pdf_8col = generar_pdf_tabla_generica("PREBALANCE DE AUDITORIA - 8 COLUMNAS", df_8col_tot, orientacion="landscape")
            col_a2.download_button("📄 Exportar Hoja 8 Col. (PDF)", pdf_8col, "Hoja_Trabajo_8_Columnas.pdf", "application/pdf", use_container_width=True)

            st.dataframe(
                df_8col_tot.style.format({
                    "1. Suma Debe": "${:,.2f}",
                    "2. Suma Haber": "${:,.2f}",
                    "3. Saldo Deudor": "${:,.2f}",
                    "4. Saldo Acreedor": "${:,.2f}",
                    "5. Ajuste Debe": "${:,.2f}",
                    "6. Ajuste Haber": "${:,.2f}",
                    "7. Saldo Ajustado Deudor": "${:,.2f}",
                    "8. Saldo Ajustado Acreedor": "${:,.2f}"
                }),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No hay movimientos contables registrados para generar la Hoja de Trabajo.")
    else:
        st.info("Sin asientos registrados en el Libro Diario.")

elif menu == "📆 7. Vencimientos y Flujo de Caja":
    st.header("📆 Gestión de Vencimientos y Proyección de Flujo de Caja")
    
    tab_venc_c, tab_venc_p, tab_cashflow = st.tabs([
        "📅 Vencimientos: Clientes", 
        "📅 Vencimientos: Proveedores", 
        "💰 Proyección de Flujo de Caja"
    ])

    hoy = datetime.date.today()

    with tab_venc_c:
        st.subheader("📋 Cuentas por Cobrar Pendientes (Clientes)")
        movs_clientes = st.session_state.get("submayores", {}).get("Clientes", [])
        
        pendientes_c = [m for m in movs_clientes if m.get("Estado") == "Pendiente"]

        if pendientes_c:
            for idx, item in enumerate(pendientes_c):
                item["Días a Vencer / Vencido"] = (item["Fecha_Vencimiento"] - hoy).days if isinstance(item.get("Fecha_Vencimiento"), datetime.date) else 0
                item["Situación"] = "🔴 Vencido" if item["Días a Vencer / Vencido"] < 0 else "🟢 En Término"

            df_vc = pd.DataFrame(pendientes_c)
            st.dataframe(df_vc[["Fecha", "Fecha_Vencimiento", "Cliente", "Concepto", "Debe (Venta/Cargo)", "Días a Vencer / Vencido", "Situación", "Estado"]], use_container_width=True, hide_index=True)

            st.divider()
            st.markdown("##### ⚙️ Gestionar Estado de Factura de Cliente")
            col_gc1, col_gc2 = st.columns(2)
            
            facturas_cli = [f"{m['Cliente']} - {m['Concepto']} (${m['Debe (Venta/Cargo)']:,.2f})" for m in pendientes_c]
            sel_f_c = col_gc1.selectbox("Seleccionar Comprobante a Actualizar", facturas_cli, key="sel_f_c_venc")
            idx_fc = facturas_cli.index(sel_f_c)
            
            nuevo_est_c = col_gc2.selectbox("Nuevo Estado", ["Pendiente", "Cobrado", "Anulado"], key="sel_nest_c")

            if st.button("Actualizar Estado de Cobro", type="primary"):
                target_item = pendientes_c[idx_fc]
                target_item["Estado"] = nuevo_est_c
                if nuevo_est_c == "Cobrado":
                    target_item["Haber (Cobro/Pago)"] = target_item["Debe (Venta/Cargo)"]

                guardar_estado_db(usr_act)
                registrar_log(usr_act, "ACTUALIZAR_VENCIMIENTO_CLIENTE", f"Actualizado estado cobro a {nuevo_est_c}")
                st.success("Estado actualizado correctamente.")
                st.rerun()
        else:
            st.info("No hay facturas pendientes de cobro a clientes.")

    with tab_venc_p:
        st.subheader("📋 Cuentas por Pagar Pendientes (Proveedores)")
        movs_proveedores = st.session_state.get("submayores", {}).get("Proveedores", [])
        
        pendientes_p = [m for m in movs_proveedores if m.get("Estado") == "Pendiente"]

        if pendientes_p:
            for idx, item in enumerate(pendientes_p):
                item["Días a Vencer / Vencido"] = (item["Fecha_Vencimiento"] - hoy).days if isinstance(item.get("Fecha_Vencimiento"), datetime.date) else 0
                item["Situación"] = "🔴 Vencido" if item["Días a Vencer / Vencido"] < 0 else "🟢 En Término"

            df_vp = pd.DataFrame(pendientes_p)
            st.dataframe(df_vp[["Fecha", "Fecha_Vencimiento", "Proveedor", "Concepto", "Haber (Compra/Deuda)", "Días a Vencer / Vencido", "Situación", "Estado"]], use_container_width=True, hide_index=True)

            st.divider()
            st.markdown("##### ⚙️ Gestionar Estado de Factura de Proveedor")
            col_gp1, col_gp2 = st.columns(2)
            
            facturas_prov = [f"{m['Proveedor']} - {m['Concepto']} (${m['Haber (Compra/Deuda)']:,.2f})" for m in pendientes_p]
            sel_f_p = col_gp1.selectbox("Seleccionar Comprobante a Actualizar", facturas_prov, key="sel_f_p_venc")
            idx_fp = facturas_prov.index(sel_f_p)
            
            nuevo_est_p = col_gp2.selectbox("Nuevo Estado", ["Pendiente", "Pagado", "Anulado"], key="sel_nest_p")

            if st.button("Actualizar Estado de Pago", type="primary"):
                target_item = pendientes_p[idx_fp]
                target_item["Estado"] = nuevo_est_p
                if nuevo_est_p == "Pagado":
                    target_item["Debe (Pago)"] = target_item["Haber (Compra/Deuda)"]

                guardar_estado_db(usr_act)
                registrar_log(usr_act, "ACTUALIZAR_VENCIMIENTO_PROVEEDOR", f"Actualizado estado pago a {nuevo_est_p}")
                st.success("Estado actualizado correctamente.")
                st.rerun()
        else:
            st.info("No hay facturas pendientes de pago a proveedores.")

    with tab_cashflow:
        st.subheader("📊 Proyección de Flujo de Caja (Cash Flow)")
        st.write("Estima la liquidez futura combinando el saldo actual disponible de caja/banco con los vencimientos de cobros y pagos.")

        saldo_disponibilidades = 0.0
        for a in st.session_state.get("libro_diario", []):
            for r in a["Renglones"]:
                if any(c_disp in r["Cuenta"].lower() for c_disp in ["caja", "banco", "valores a depositar"]):
                    if r["Tipo"] == "Debe":
                        saldo_disponibilidades += r["Monto"]
                    else:
                        saldo_disponibilidades -= r["Monto"]

        flujos = []

        movs_cli = st.session_state.get("submayores", {}).get("Clientes", [])
        for m in movs_cli:
            if m.get("Estado") == "Pendiente" and isinstance(m.get("Fecha_Vencimiento"), datetime.date):
                flujos.append({
                    "Fecha Vencimiento": m["Fecha_Vencimiento"],
                    "Mes/Año": m["Fecha_Vencimiento"].strftime("%Y-%m"),
                    "Tipo": "Entrada (Cobro Cliente)",
                    "Concepto": f"{m['Cliente']} - {m['Concepto']}",
                    "Ingreso ($)": m.get("Debe (Venta/Cargo)", 0.0),
                    "Egreso ($)": 0.0
                })

        movs_prv = st.session_state.get("submayores", {}).get("Proveedores", [])
        for m in movs_prv:
            if m.get("Estado") == "Pendiente" and isinstance(m.get("Fecha_Vencimiento"), datetime.date):
                flujos.append({
                    "Fecha Vencimiento": m["Fecha_Vencimiento"],
                    "Mes/Año": m["Fecha_Vencimiento"].strftime("%Y-%m"),
                    "Tipo": "Salida (Pago Proveedor)",
                    "Concepto": f"{m['Proveedor']} - {m['Concepto']}",
                    "Ingreso ($)": 0.0,
                    "Egreso ($)": m.get("Haber (Compra/Deuda)", 0.0)
                })

        tot_ing_proj = sum(f["Ingreso ($)"] for f in flujos)
        tot_egr_proj = sum(f["Egreso ($)"] for f in flujos)
        saldo_final_proj = saldo_disponibilidades + tot_ing_proj - tot_egr_proj

        cf1, cf2, cf3, cf4 = st.columns(4)
        cf1.metric("💵 Saldo Inicial (Caja/Banco)", f"${saldo_disponibilidades:,.2f}")
        cf2.metric("📈 Ingresos a Cobrar", f"${tot_ing_proj:,.2f}")
        cf3.metric("📉 Egresos a Pagar", f"${tot_egr_proj:,.2f}")
        cf4.metric("🏦 Saldo Final Proyectado", f"${saldo_final_proj:,.2f}")
        st.write("")

        if flujos:
            df_flujos = pd.DataFrame(flujos).sort_values("Fecha Vencimiento")
            
            st.markdown("##### 📝 Detalle Cronológico de Vencimientos Proyectados")
            st.dataframe(df_flujos, use_container_width=True, hide_index=True)

            resumen_cf = df_flujos.groupby("Mes/Año").agg({
                "Ingreso ($)": "sum",
                "Egreso ($)": "sum"
            }).reset_index()

            resumen_cf["Flujo Neto Mensual ($)"] = resumen_cf["Ingreso ($)"] - resumen_cf["Egreso ($)"]
            
            saldos_acum = []
            saldo_corr = saldo_disponibilidades
            for _, r in resumen_cf.iterrows():
                saldo_corr += r["Flujo Neto Mensual ($)"]
                saldos_acum.append(saldo_corr)

            resumen_cf["Saldo Caja Proyectado ($)"] = saldos_acum

            st.markdown("##### 📈 Proyección Agrupada por Mes")
            st.dataframe(
                resumen_cf.style.format({
                    "Ingreso ($)": "${:,.2f}",
                    "Egreso ($)": "${:,.2f}",
                    "Flujo Neto Mensual ($)": "${:,.2f}",
                    "Saldo Caja Proyectado ($)": "${:,.2f}"
                }),
                use_container_width=True,
                hide_index=True
            )

            pdf_cf = generar_pdf_tabla_generica("PROYECCION DE FLUJO DE CAJA (CASH FLOW)", resumen_cf)
            st.download_button("📄 Exportar Flujo de Caja (PDF)", pdf_cf, "Flujo_de_Caja_Proyectado.pdf", "application/pdf")
        else:
            st.info("No hay cobros ni pagos pendientes programados para proyectar el flujo de caja.")
