# shell.sh FUNCTION PATHS START : one process for each path, as in a script
i=0
while IFS= read -r p; do
  if [ "$i" -ge "$3" ]; then
    case $1 in
      "realpath") r=$(realpath -- "$p" 2>&1) ;;
      "realpath -e") r=$(realpath -e -- "$p" 2>&1) ;;
      "realpath -m") r=$(realpath -m -- "$p" 2>&1) ;;
      "realpath -m -s") r=$(realpath -m -s -- "$p" 2>&1) ;;
    esac && printf '%s\tO\t%s\n' "$i" "$r" || printf '%s\tE\t%s\n' "$i" "${r##*: }"
  fi
  i=$((i + 1))
done < "$2"
