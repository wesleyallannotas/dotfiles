#!/bin/sh
# Osvaldo Cruz, SP, BR (OpenWeather city ID; the name alone is ambiguous)
# Módulo com tail = true: um clique (USR1 via pgrep --parent %pid%) alterna entre só a
# temperatura e temperatura + cidade, estado e país, como o módulo de data.
# Padrão do wiki do polybar: https://github.com/polybar/polybar/wiki/Module:-script

t=0
sleep_pid=0

toggle() {
    t=$((1 - t))
    kill "$sleep_pid" 2>/dev/null
}
trap toggle USR1

while true; do
    # Busca os dados a cada 30 min; em caso de falha tenta de novo em 1 min.
    out=$(python3 "$HOME/.config/polybar/scripts/weather/main.py" -i 3455756 -u metric -L) \
        && delay=1800 || delay=60

    while true; do
        if [ "$t" -eq 0 ]; then echo "${out%%,*}"; else echo "$out"; fi
        sleep "$delay" &
        sleep_pid=$!
        # wait só retorna 0 quando o sleep termina sozinho (hora de atualizar);
        # interrompido pelo clique, apenas reimprime com o novo estado.
        wait "$sleep_pid" && break
    done
done
