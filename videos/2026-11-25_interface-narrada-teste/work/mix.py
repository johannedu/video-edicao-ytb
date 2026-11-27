import subprocess, sys
S = "C:/Users/deuse/OneDrive/Documentos/edicao-video-ytb/sfx/"
M = "C:/Users/deuse/OneDrive/Documentos/edicao-video-ytb/musicas/ES_Sparsio - Christoffer Moe Ditlevsen.mp3"
W = S+"whoosh/"; C = S+"click/"; P = S+"pop/"; X = S+"extras/"
ev = [  # (tempo, arquivo, dB)
 (0.50, W+"ES_Swooshes, Whoosh, Designed, Swoosh, Light - Epidemic Sound.wav", -16),
 (1.08, P+"ES_User Interface, Click, Pops, Glass, UI, Pops - Epidemic Sound.wav", -18),
 (1.26, P+"ES_User Interface, Click, Pops, Glass, UI, Pops - Epidemic Sound.wav", -19),
 (1.44, P+"ES_User Interface, Click, Pops, Glass, UI, Pops - Epidemic Sound.wav", -20),
 (2.10, P+"ES_Games, Video, Menu UI, Notification 02 - Epidemic Sound.wav", -14),
 (3.12, W+"ES_Designed, Whoosh, Medium Transition - Epidemic Sound.wav", -13),
 (4.40, P+"pop_03_pop.wav", -18),
 (4.90, W+"ES_User Interface, Motion, Swipe 08 - Epidemic Sound.wav", -16),
 (5.90, C+"ES_User Interface, Click, UI Buttons, Confirm, Option - Epidemic Sound.wav", -10),
 (5.96, X+"ES_Musical, Chime, Twinkle, Wood, Positive 04 - Epidemic Sound.wav", -18),
 (6.12, W+"ES_Designed, Whoosh, Medium Transition - Epidemic Sound.wav", -13),
 (6.56, P+"ES_User Interface, Click, UI Buttons, Bubbly, Select - Epidemic Sound.wav", -16),
 (7.46, P+"ES_User Interface, Click, UI Buttons, Bubbly, Select - Epidemic Sound.wav", -16),
 (8.07, P+"ES_User Interface, Click, UI Buttons, Bubbly, Select - Epidemic Sound.wav", -16),
 (8.62, W+"ES_User Interface, Motion, Short Swish, Thin, Fast, Variations - Epidemic Sound.wav", -16),
 (8.83, X+"ES_Magic, Shimmer, Shing, Ringing Chime - Epidemic Sound.wav", -22),
 (9.47, W+"ES_Designed, Whoosh, Medium Transition - Epidemic Sound.wav", -13),
 (9.79, P+"ES_User Interface, Click, UI Buttons, Bubbly, Option - Epidemic Sound.wav", -12),
 (11.29, P+"pop_05_pop.wav", -18),
 (12.55, C+"ES_User Interface, Click, UI Buttons, Confirm, Menu - Epidemic Sound.wav", -10),
]
D = 14.5
args = ["ffmpeg", "-v", "error", "-y", "-i", "public/narracao.wav", "-i", M]
for _, f, _ in ev: args += ["-i", f]
fc = ["[0:a]adelay=300|300,apad=whole_dur=%s,asplit=2[voz][sc]" % D,
      "[1:a]atrim=0:%s,volume=-21dB,afade=t=in:d=0.4,afade=t=out:st=%s:d=1.2[mus0]" % (D, D-1.3),
      "[mus0][sc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[mus]"]
lab = []
for i, (t, f, db) in enumerate(ev):
    ms = int(t*1000)
    fc.append(f"[{i+2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={db}dB,adelay={ms}|{ms}[e{i}]"); lab.append(f"[e{i}]")
fc.append("[voz][mus]" + "".join(lab) + f"amix=inputs={len(ev)+2}:normalize=0:duration=first,atrim=0:{D},loudnorm=I=-14:TP=-1.5:LRA=11[out]")
args += ["-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", "work/mix.wav"]
subprocess.run(args, check=True)
subprocess.run(["ffmpeg","-v","error","-y","-i","work/motion_v01.mp4","-i","work/mix.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","256k","-shortest","render/interface-narrada_teste_v01.mp4"], check=True)
print("ok")
