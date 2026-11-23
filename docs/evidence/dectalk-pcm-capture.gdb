set pagination off
set height 0
set width 0
set $n = 0
handle SIGUSR1 SIGUSR2 SIG33 SIG34 SIG35 SIGPWR nostop noprint pass
break *0x7512a510
commands
silent
set $wf = *(char**)($esp+12)
printf "=== WAVEFORMATEX tag=%d channels=%d samplesPerSec=%d avgBytesPerSec=%d blockAlign=%d bitsPerSample=%d ===\n", *(unsigned short*)$wf, *(unsigned short*)($wf+2), *(int*)($wf+4), *(int*)($wf+8), *(unsigned short*)($wf+12), *(unsigned short*)($wf+14)
continue
end
break *0x7512a930
commands
silent
set $pwh = *(char**)($esp+8)
set $data = *(char**)$pwh
set $len = *(int*)($pwh+4)
if $data != 0 && $len > 0
printf "waveOutWrite #%d len=%d\n", $n, $len
eval "dump binary memory /wine/pcm_%02d.bin $data $data+$len", $n
set $n = $n + 1
end
if $n >= 16
detach
quit
end
continue
end
continue
