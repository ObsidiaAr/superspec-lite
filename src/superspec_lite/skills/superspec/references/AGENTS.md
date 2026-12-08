# SuperSpec

Invoca `$superspec` para iniciar, continuar o recuperar. Las instrucciones complementan las skills nativas de Spec Kit.

Antes de Implement o de editar aplicación, identifica la feature y ejecuta `superspec start --feature <ID> --gate pre-implement`. Un error bloquea la implementación. Preserva cambios y verifica la rama antes de retomar ediciones. Vincula cada commit con los trailers Git `Feature: <ID>` y `Tasks: <IDs separados por comas>`. Verifica pruebas y evidencias con post-implement. Prepara PR, integra, publica o ejecuta operaciones destructivas solo con la autorización correspondiente.
