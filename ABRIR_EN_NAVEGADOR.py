from servidor_ritmo import serve
try:
    serve()
except OSError as e:
    print('No se pudo iniciar RITMO: '+str(e)+'\nCierra otras ventanas del servidor RITMO y vuelve a intentarlo.')
    input('Pulsa Enter para salir. ')
