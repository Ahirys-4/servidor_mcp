import os
# Importa el módulo 'os' para leer variables de entorno del sistema

import mysql.connector
# Importa el conector oficial de MySQL para Python

from mysql.connector import Error
# Importa la clase Error para capturar excepciones específicas de MySQL

from dotenv import load_dotenv
# Importa la función que carga variables desde un archivo .env

from fastmcp import FastMCP
# Importa la clase principal del framework MCP (Model Context Protocol)

from openai import OpenAI
# Importa el cliente de OpenAI (se usará también para Groq, que es compatible)

load_dotenv()
# Ejecuta la carga de variables de entorno definidas en el archivo .env
# (quedan disponibles vía os.getenv)

mcp = FastMCP("Servidor Demo")
# Crea la instancia del servidor MCP, con el nombre "Servidor Demo"


def conectar_bd():
    # Define una función que crea y regresa una conexión a la base de datos
    """Crea y regresa una conexión a la base de datos usando datos del .env"""
    # Docstring: explica el propósito de la función

    return mysql.connector.connect(
        # Llama al método connect() del conector MySQL y regresa el objeto conexión
        host=os.getenv("DB_HOST"),
        # Lee el host de la BD desde la variable de entorno DB_HOST
        port=os.getenv("DB_PORT"),
        # Lee el puerto de la BD desde la variable de entorno DB_PORT
        user=os.getenv("DB_USER"),
        # Lee el usuario de la BD desde la variable de entorno DB_USER
        password=os.getenv("DB_PASSWORD"),
        # Lee la contraseña de la BD desde la variable de entorno DB_PASSWORD
        database=os.getenv("DB_NAME"),
        # Lee el nombre de la base de datos desde la variable de entorno DB_NAME
    )


@mcp.tool
# Decorador que registra la siguiente función como una "tool" (herramienta)
# disponible para el servidor MCP
def suma(a: int, b: int) -> int:
    # Define la función suma, recibe dos enteros y regresa un entero
    """Suma dos números"""
    # Docstring: descripción que verá el cliente/modelo que use esta tool
    return a + b
    # Regresa la suma de los dos parámetros


@mcp.tool
# Registra saludar() como otra tool del servidor
def saludar(nombre: str) -> str:
    # Define la función, recibe un string (nombre) y regresa un string
    return f"Hola {nombre}"
    # Regresa un saludo formateado con el nombre recibido


@mcp.tool
# Registra crear_archivo() como tool
def crear_archivo(nombre_archivo: str, contenido: str) -> str:
    # Recibe el nombre del archivo y el contenido a escribir
    """Crea un archivo de texto con el contenido especificado."""
    # Docstring descriptivo
    try:
        # Inicia bloque try para capturar posibles errores de E/S
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            # Abre (o crea) el archivo en modo escritura ("w") con codificación UTF-8
            # El "with" garantiza que el archivo se cierre automáticamente al terminar
            archivo.write(contenido)
            # Escribe el contenido recibido dentro del archivo
        return f"Archivo '{nombre_archivo}' creado correctamente"
        # Si todo salió bien, regresa mensaje de éxito

    except Exception as e:
        # Captura cualquier excepción (permisos, ruta inválida, etc.)
        return f"Error: {str(e)}"
        # Regresa un mensaje de error con el detalle de la excepción


@mcp.tool
# Registra consultar_bd() como tool
def consultar_bd(consulta: str) -> str:
    # Recibe una cadena con la consulta SQL a ejecutar
    """Ejecuta una consulta SQL de tipo SELECT y regresa los resultados."""
    # Docstring descriptivo
    try:
        # Inicia bloque try para capturar errores de conexión/consulta
        conexion = conectar_bd()
        # Abre una nueva conexión a la BD usando la función definida arriba
        cursor = conexion.cursor()
        # Crea un cursor para poder ejecutar sentencias SQL
        cursor.execute(consulta)
        # Ejecuta la consulta SQL recibida como parámetro
        resultados = cursor.fetchall()
        # Obtiene todas las filas resultantes de la consulta
        cursor.close()
        # Cierra el cursor para liberar recursos
        conexion.close()
        # Cierra la conexión a la base de datos
        return str(resultados)
        # Convierte los resultados (lista de tuplas) a string y los regresa

    except Error as e:
        # Captura errores específicos de mysql.connector (sintaxis SQL, conexión, etc.)
        return f"Error de base de datos: {str(e)}"
        # Regresa un mensaje de error con el detalle


cliente_ia = OpenAI(
    # Crea una instancia del cliente OpenAI (reutilizado para Groq)
    api_key=os.getenv("GROQ_API_KEY"),
    # Usa la API key de Groq leída del .env
    base_url="https://api.groq.com/openai/v1"
    # Apunta el cliente al endpoint de Groq en vez del de OpenAI
)


@mcp.tool
# Registra preguntar_ia() como tool
def preguntar_ia(pregunta: str) -> str:
    # Recibe la pregunta del usuario como string
    """Envía una pregunta a la IA (Groq/Llama) y regresa la respuesta generada."""
    # Docstring descriptivo
    try:
        # Inicia bloque try para capturar errores de la llamada a la API
        respuesta = cliente_ia.chat.completions.create(
            # Llama al endpoint de chat completions
            model="llama-3.3-70b-versatile",
            # Especifica el modelo de Groq a usar
            messages=[
                # Lista de mensajes que arma la conversación
                {"role": "system", "content": "Eres un asistente útil y conciso."},
                # Mensaje de sistema: define el comportamiento del asistente
                {"role": "user", "content": pregunta}
                # Mensaje del usuario: la pregunta recibida como parámetro
            ],
            max_tokens=500,
            # Límite máximo de tokens en la respuesta generada
        )
        return respuesta.choices[0].message.content
        # Extrae y regresa solo el texto de la primera respuesta generada

    except Exception as e:
        # Captura cualquier error (API caída, key inválida, etc.)
        return f"Error al consultar la IA: {str(e)}"
        # Regresa un mensaje de error con el detalle


if __name__ == "__main__":
    # Verifica que el script se esté ejecutando directamente (no importado)
    mcp.run()
    # Inicia el servidor MCP, quedando a la espera de peticiones