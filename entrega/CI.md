# GitHub Actions: fallo detectado y corrección

El workflow `pruebas` instala las dependencias y ejecuta `python -m pytest psets/proyecto -v` en Ubuntu con Python 3.11. No acepta una suite sin tests ni ignora fallos.

Se verificó el 11 de diciembre de 2026 en el fork Antho100121:

- [Base aprobada, ejecución 48869617277](https://github.com/Antho100121/data-science-end-to-end/actions/runs/48869617277).
- [Fallo controlado, ejecución 48869610519](https://github.com/Antho100121/data-science-end-to-end/actions/runs/48869610519): un test `assert 1 == 2` en la rama separada `verificacion-ci/fallo-controlado-20261211` provoca estado failure.
- [Corrección aprobada, ejecución 48874148311](https://github.com/Antho100121/data-science-end-to-end/actions/runs/48874148311): se elimina únicamente el test deliberadamente incorrecto, commit `dcb5384c8823c3b6728f05fef4ec1cdd14650435`, y la misma suite vuelve a success.

El test fallido nunca se incorporó a master. El historial se conserva para revisar el ejercicio. Las pruebas de notebooks, MLflow, Docker, dbt, Spark y Kestra se ejecutan además localmente y guardan evidencia en este repositorio; CI cubre las pruebas automatizadas del proyecto.

[Estado de la rama final y ejecuciones del workflow](https://github.com/Antho100121/data-science-end-to-end/actions/workflows/pruebas.yml?query=branch%3Amaster).
