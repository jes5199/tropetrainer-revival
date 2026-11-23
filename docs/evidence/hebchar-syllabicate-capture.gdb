set pagination off
set height 0
set width 0
set $hits = 0
handle SIGUSR1 SIGUSR2 SIG33 SIG34 SIG35 SIGPWR nostop noprint pass
break *0x01e9d6c3
commands
silent
printf "\n=== WORD len=%d ===\n", *(int*)($esp+0xc)
continue
end
break *0x01ea02e3
commands
silent
set $p = $eax
printf "i=%d SoS=%d EoS=%d Dag=%d Met=%d Maq=%d EoW=%d\n", *(int*)($ebp-0x20), *(unsigned char*)($p-0x1d), *(unsigned char*)($p-0x1e), *(unsigned char*)($p-9), *(unsigned char*)($p-0xa), *(unsigned char*)($p-0xb), *(unsigned char*)($p-0x3e)
if *(int*)($p-4) != 0
printf "  Cons "
x/32xb *(char**)($p-4)
end
if *(int*)($p-8) != 0
printf "  Vowel "
x/32xb *(char**)($p-8)
end
if *(int*)($p-0x3c) != 0
printf "  VowelSound "
x/32xb *(char**)($p-0x3c)
end
set $hits = $hits + 1
if $hits >= 44
detach
quit
end
continue
end
continue
