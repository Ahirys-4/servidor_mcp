 
import os                              # Para leer variables de entorno (.env)
import mysql.connector                 # Librería para conectarnos a MySQL/MariaDB
from mysql.connector import Error      # Clase de error específica de MySQL/MariaDB
from dotenv import load_dotenv         # Para cargar el archivo .env con nuestras credenciales
from fastmcp import FastMCP            # Framework para crear el servidor MCP
from openai import OpenAI              # Cliente oficial para conectarnos a la API de OpenAI (ChatGPT)
 
# Cargamos las variables definidas en el archivo .env (host de BD, usuario,
# password, nombre de la base y la API key de OpenAI) para no dejarlas escritas
# directamente en el código (esto es una buena práctica de seguridad).
load_dotenv()
 
# Creamos la instancia principal del servidor MCP y le damos un nombre.
# A partir de aquí, cada función marcada con @mcp.tool se convierte en un
# "método" que el servidor expone y que puede ser llamado desde el MCP Inspector.
mcp = FastMCP("Servidor Demo")
 
 
def conectar_bd():
    """
    Crea y regresa una conexión a la base de datos usando los datos del .env.
    Esta función NO es un @mcp.tool, es una función auxiliar interna que se
    usa dentro de consultar_bd() para no repetir el código de conexión.
    """
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),          # Dirección del servidor de la BD (ej. 127.0.0.1)
        port=os.getenv("DB_PORT"),          # Puerto de conexión (por default MySQL/MariaDB usa 3306)
        user=os.getenv("DB_USER"),          # Usuario con permisos sobre la base de datos
        password=os.getenv("DB_PASSWORD"),  # Contraseña de ese usuario
        database=os.getenv("DB_NAME"),      # Nombre de la base de datos a la que nos conectamos
    )
 
 
# -----------------------------------------------------------------------------
# Métodos de prueba simples (no forman parte de los 3 requeridos por la
# actividad, pero se dejan porque ya estaban en el proyecto original)
# -----------------------------------------------------------------------------
@mcp.tool
def suma(a: int, b: int) -> int:
    """Suma dos números y regresa el resultado. Método de prueba básico."""
    return a + b
 
 
@mcp.tool
def saludar(nombre: str) -> str:
    """Regresa un saludo con el nombre que se le pase. Método de prueba básico."""
    return f"Hola {nombre}"
 
 
# =============================================================================
# MÉTODO 1: Crear un archivo y guardar información en texto plano
# =============================================================================
@mcp.tool
def crear_archivo(nombre_archivo: str, contenido: str) -> str:
    """
    Crea (o sobrescribe) un archivo de texto en el disco y guarda dentro
    el contenido en texto plano que se reciba como parámetro.
 
    Parámetros:
        nombre_archivo (str): nombre o ruta del archivo a crear, ej. "notas.txt"
        contenido (str): texto que se va a escribir dentro del archivo
 
    Regresa:
        str: mensaje confirmando que el archivo se creó, o el error si algo falló
    """
    try:
        # "w" = modo escritura (crea el archivo si no existe, y lo sobrescribe si ya existe)
        # encoding="utf-8" asegura que acentos y caracteres especiales se guarden bien
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(contenido)  # Escribimos el texto plano dentro del archivo
 
        return f"Archivo '{nombre_archivo}' creado correctamente"
 
    except Exception as e:
        # Capturamos cualquier error (permisos denegados, ruta inválida, etc.)
        return f"Error: {str(e)}"
 
 
# =============================================================================
# MÉTODO 2: Conectarse a una base de datos y ejecutar una consulta
# =============================================================================
@mcp.tool
def consultar_bd(consulta: str) -> str:
    """
    Recibe una consulta SQL (normalmente un SELECT), la ejecuta contra la
    base de datos configurada en el .env, y regresa los resultados.
 
    Parámetros:
        consulta (str): la sentencia SQL a ejecutar, ej. "SELECT * FROM clientes;"
 
    Regresa:
        str: los resultados de la consulta convertidos a texto, o el error si falla
    """
    try:
        conexion = conectar_bd()          # Abrimos la conexión usando la función auxiliar
        cursor = conexion.cursor()        # El cursor es lo que nos permite ejecutar SQL
        cursor.execute(consulta)          # Ejecutamos la consulta que llegó como parámetro
        resultados = cursor.fetchall()    # Traemos todas las filas que regresó la consulta
 
        cursor.close()                    # Cerramos el cursor (ya no lo necesitamos)
        conexion.close()                  # Cerramos la conexión a la base de datos
 
        return str(resultados)            # Convertimos la lista de resultados a texto
 
    except Error as e:
        # Error es la excepción propia de mysql.connector: credenciales inválidas,
        # tabla inexistente, sintaxis SQL incorrecta, etc.
        return f"Error de base de datos: {str(e)}"
 
 
# =============================================================================
# MÉTODO 3: Conectarse a una IA (ChatGPT / OpenAI) y ejecutar un prompt
# =============================================================================
 
# Creamos el cliente de OpenAI una sola vez, fuera de la función, para no
# tener que reconstruirlo cada vez que alguien llame a preguntar_ia().
# No se especifica base_url porque OpenAI es el servicio nativo de esta librería.
cliente_ia = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")  # La API key se lee del .env, nunca se escribe aquí
)
 
 
@mcp.tool
def preguntar_ia(pregunta: str) -> str:
    """
    Envía un prompt (pregunta) a ChatGPT usando la API de OpenAI y regresa
    el texto generado por la IA para mostrarlo en pantalla.
 
    Parámetros:
        pregunta (str): el prompt o pregunta que se le quiere hacer a la IA
 
    Regresa:
        str: la respuesta generada por ChatGPT, o un mensaje de error si algo falla
    """
    try:
        # chat.completions.create() es el método que envía la conversación al modelo
        respuesta = cliente_ia.chat.completions.create(
            model="gpt-4o-mini",  # Modelo de OpenAI: rápido y económico para pruebas
            messages=[
                # El mensaje "system" define el comportamiento general del asistente
                {"role": "system", "content": "Eres un asistente útil y conciso."},
                # El mensaje "user" es el prompt que el usuario quiere que la IA responda
                {"role": "user", "content": pregunta}
            ],
            max_tokens=500,  # Límite de longitud de la respuesta generada
        )
 
        # La respuesta viene en una estructura anidada; aquí extraemos solo el texto
        return respuesta.choices[0].message.content
 
    except Exception as e:
        # Captura errores de red, de autenticación (API key inválida), de saldo
        # insuficiente en la cuenta de OpenAI, etc.
        return f"Error al consultar la IA: {str(e)}"
 
 
# -----------------------------------------------------------------------------
# Punto de entrada: esto se ejecuta solo cuando corres "python3 server.py"
# directamente (no cuando el archivo se importa desde otro módulo).
# mcp.run() levanta el servidor MCP y lo deja escuchando peticiones.
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    mcp.run()
 