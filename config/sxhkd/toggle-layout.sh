#!/bin/sh
# Alterna entre us-intl e br-abnt2, carregando um layout por vez: com dois
# layouts juntos (grupos XKB) o sxhkd 0.6.2 prende a mesma tecla a dois atalhos.
# -option "" limpa opções antigas, já que o setxkbmap as acumula (setxkbmap(1)).
if [ "$(setxkbmap -query | awk '/^layout/{print $2}')" = "br" ]; then
    setxkbmap -layout us -variant intl -option ""
else
    setxkbmap -layout br -variant abnt2 -option ""
fi

# O sxhkd só lê o mapa de teclas ao iniciar: reinicia para os atalhos seguirem
# o layout novo (o mesmo que o super + alt + r fazia), esperando o antigo sair
# para não disputar os grabs.
pkill -u "$(id -u)" -x sxhkd
while pgrep -u "$(id -u)" -x sxhkd >/dev/null; do sleep 0.1; done
sxhkd &
