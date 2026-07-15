#Instrucciones para un servidor MCP

##Python --version
Muestra la version actual de python

## python -m venv mi_mcp_server
Crear un entorno virtual

## Set.ExecutionPolicy Bypass -Scope Process
Desbloquea la ejecucion de script de terceros

## .\mi_mcp_server\Scripts\Activate.ps1
Comando para activar el entorno virtual 

## deactivate
Concluye y cierra el entorno virtual 

## python -m pip install --upgrade pip
Actualiza PIP

## pip install fastmcp
 Instala FastMCP

 ## pip install uv
 UV es la alternativa mejorada del entorno virtual tradicional

 ## pip install python-dotenv
 dotenv es una libreria que sirve para cargar variables

 ## pip install openai
 Paqute utilizado para conectarnos a ChatGPT

 ## pip install anthropic
 Instala el cliente de Antripic

 ## python server.py
 ## fastmcp run server.py
 Ejecuta y deja corriendo el servidor de MCP.  Es justo cuando ejecutamos el archivo server.py