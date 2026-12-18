import json,re,subprocess
A=[[0.4,7.314],[7.89,11.06],[19.13,10.316],[29.63,7.992],[37.8,10.188],[48.17,7.488],[55.84,11.776],[67.8,14.274]]
G=[4,5,5,6,4,4,5,5]
P=[("ຫິວ ແຕ່ບໍ່ມີເວລາ?","ຫິວ ແຕ່ບໍ່ມີເວລາ?","W01-roll"),
("ຢາກກິນແຊບ ແຕ່ຢາກໄວ?","ຢາກກິນແຊບ ແຕ່ຢາກໄວ?","W09-quesadilla"),
("ມາເບິ່ງນີ້ເລີຍ!","ມາເບິ່ງນີ້ເລີຍ!","W07-fill"),
("ແຜ່ນແຣັບ ແປດແບບ ຈາກ ກູດ ເອັກ ຟູດ!","ແຜ່ນແຣັບ 8 ແບບ\\Nຈາກ GoodsxFoods!","W02-stack"),
("ເລີ່ມຈາກ ມິດຊັນ ສີ່ລົດຊາດ.","ເລີ່ມຈາກ MISSION 4 ລົດຊາດ","W12-buffet"),
("ແບບທີໜຶ່ງ ຫົວຜັກບົ່ວ ກັບ ຕົ້ນຫອມ.","ແບບທີ 1: ຫົວຜັກບົ່ວ & ຕົ້ນຫອມ","W03-chives"),
("ແບບທີສອງ ທັນຍະພືດ.","ແບບທີ 2: ທັນຍະພືດ","W04-chia"),
("ແບບທີສາມ ກະທຽມ ຫອມໆ.","ແບບທີ 3: ກະທຽມ ຫອມໆ","W05-garlic"),
("ແບບທີສີ່ ເມັດຊຽ.","ແບບທີ 4: ເມັດຊຽ","W04-chia"),
("ຕໍ່ໄປ ຍີ່ຫໍ້ ຄວິກ!","ຕໍ່ໄປ ຍີ່ຫໍ້ QUIX!","W02-stack"),
("ແບບດັ້ງເດີມ ແປດນິ້ວ.","ແບບດັ້ງເດີມ 8 ນິ້ວ","W06-pan"),
("ແລະ ແບບກະທຽມ ສາມຮ້ອຍຫົກສິບກຣາມ.","ແລະ ແບບກະທຽມ 360 ກຣາມ","W05-garlic"),
("ສ່ວນ ຊິກເນເຈີ ແບບຫົກນິ້ວ ສອງຊະນິດ.","SIGNATURE 6 ນິ້ວ 2 ຊະນິດ","W12-buffet"),
("ນ້ອຍ ຫຼື ໃຫຍ່ ເລືອກໄດ້ ຕາມໃຈ!","ນ້ອຍ ຫຼື ໃຫຍ່ ເລືອກໄດ້ ຕາມໃຈ!","W10-cafe"),
("ວິທີກິນ ງ່າຍຫຼາຍ!","ວິທີກິນ ງ່າຍຫຼາຍ!","W07-fill"),
("ອຸ່ນ ໃນກະທະແຫ້ງ ທັງສອງດ້ານ.","ອຸ່ນ ໃນກະທະແຫ້ງ ທັງສອງດ້ານ","W06-pan"),
("ແຜ່ນນຸ່ມ ພັບງ່າຍ.","ແຜ່ນນຸ່ມ ພັບງ່າຍ","W01-roll"),
("ໃສ່ໄສ້ທີ່ມັກ.","ໃສ່ໄສ້ທີ່ມັກ","W07-fill"),
("ມ້ວນໃຫ້ແໜ້ນ.","ມ້ວນໃຫ້ແໜ້ນ","W01-roll"),
("ພ້ອມກິນ!","ພ້ອມກິນ!","W11-truck"),
("ຕອນເຊົ້າ ໃສ່ໄຂ່ ຊີສ ໄສ້ກອກ.","ຕອນເຊົ້າ: ໄຂ່ · ຊີສ · ໄສ້ກອກ","W08-breakfast"),
("ຕອນສວາຍ ໄກ່ປີ້ງ ກັບຜັກສະຫຼັດ.","ຕອນສວາຍ: ໄກ່ປີ້ງ & ຜັກສະຫຼັດ","W07-fill"),
("ຫຼື ຈີ່ກັບຊີສ ກອບນອກ ຍືດໃນ!","ຫຼື ຈີ່ກັບຊີສ ກອບນອກ ຍືດໃນ!","W09-quesadilla"),
("ແຜ່ນດຽວ ເຮັດໄດ້ຫຼາຍເມນູ!","ແຜ່ນດຽວ ເຮັດໄດ້ຫຼາຍເມນູ!","W12-buffet"),
("ເປີດຮ້ານກາເຟ ບໍ?","ເປີດຮ້ານກາເຟ ບໍ?","W10-cafe"),
("ຮ້ານອາຫານ ຫຼື ລົດຂາຍອາຫານ?","ຮ້ານອາຫານ ຫຼື ລົດຂາຍອາຫານ?","W11-truck"),
("ໂຮງແຮມ ບຸບເຟ່ ກໍໃຊ້ໄດ້.","ໂຮງແຮມ ບຸບເຟ່ ກໍໃຊ້ໄດ້","W12-buffet"),
("ຈັດມຸມແຣັບ ໃຫ້ລູກຄ້າ ເລືອກໄສ້ເອງ!","ຈັດມຸມແຣັບ\\Nໃຫ້ລູກຄ້າ ເລືອກໄສ້ເອງ!","W10-cafe"),
("ຂໍ້ມູນຈາກ ກະຊວງກະສິກຳອາເມລິກາ.","ຂໍ້ມູນຈາກ USDA","W02-stack"),
("ແຜ່ນຕໍຕີຢາ ໜຶ່ງຮ້ອຍກຣາມ.","ແຜ່ນຕໍຕີຢາ 100 ກຣາມ","W06-pan"),
("ມີພະລັງງານ ປະມານສອງຮ້ອຍເກົ້າສິບເຈັດ ກິໂລແຄລໍຣີ.","ພະລັງງານ ປະມານ 297 kcal","W03-chives"),
("ສ່ວນຫຼາຍ ເຮັດຈາກແປ້ງສາລີ.","ສ່ວນຫຼາຍ ເຮັດຈາກແປ້ງສາລີ","W04-chia"),
("ຜູ້ທີ່ແພ້ ກວດຊອງກ່ອນເດີ້.","ຜູ້ທີ່ແພ້ ກວດຊອງກ່ອນເດີ້","W05-garlic"),
("ເປີດຊອງແລ້ວ ປິດໃຫ້ແໜ້ນ.","ເປີດຊອງແລ້ວ ປິດໃຫ້ແໜ້ນ","W02-stack"),
("ແຜ່ນແຣັບ ແປດແບບ ມີພ້ອມແລ້ວ!","ແຜ່ນແຣັບ 8 ແບບ ມີພ້ອມແລ້ວ!","W03-chives"),
("ສັ່ງເລີຍ ທີ່ ກູດ ເອັກ ຟູດ ດອດ ຄອມ.","ສັ່ງເລີຍ goodsxfoods.com","W01-roll"),
("ໂທ ສູນສອງສູນ ຫ້າຫ້າ ສີ່ສີ່ ເກົ້າເກົ້າ ເຈັດສາມ.","ໂທ 020 5544 9973","W08-breakfast"),
("ຂາຍຍົກ ຂາຍຍ່ອຍ ສັ່ງໄດ້ເລີຍເດີ້!","ຂາຍຍົກ · ຂາຍຍ່ອຍ!","W09-quesadilla")]
assert len(P)==sum(G)==38
PH,CG,LEAD,TAIL=0.55,1.5,0.6,3.0
# 1. split every cue into phrases at silences
segs=[];k=0
for gi,(s,d) in enumerate(A):
    n=G[gi]; seg=P[k:k+n]
    out=subprocess.run(["ffmpeg","-v","info","-ss",str(s),"-t",str(d),"-i","vt.wav","-af","silencedetect=noise=-35dB:d=0.07","-f","null","-"],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",out)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",out)]
    cand=[((a+b2)/2,b2-a) for a,b2 in zip(st,en) if 0.4<(a+b2)/2<d-0.4]
    Ls=[len(re.sub(r'[^\u0e80-\u0eff]','',x[0])) for x in seg]; tot=sum(Ls)
    exps=[d*sum(Ls[:j+1])/tot for j in range(n-1)]
    from functools import lru_cache
    @lru_cache(None)
    def best(j,ci):
        if j==len(exps): return (0.0,())
        r=(1e9,())
        for c in range(ci,len(cand)-(len(exps)-j-1)):
            m,w=cand[c]; cost=abs(m-exps[j])-1.5*w
            sub=best(j+1,c+1); 
            if cost+sub[0]<r[0]: r=(cost+sub[0],(m,)+sub[1])
        return r
    picks=best(0,0)[1]; assert len(picks)==n-1,(gi,cand)
    b=[0.0]+list(picks); snap=[round(p-e,2) for p,e in zip(picks,exps)]
    b.append(d)
    print(f"c{gi+1}: splits {[round(x,2) for x in b]} err {snap}")
    for j in range(n): segs.append((gi,s+b[j],b[j+1]-b[j]))
    k+=n
# 2. place phrases with gaps
T=[];t=LEAD
for i,(gi,s,d) in enumerate(segs):
    if i: t+= CG if gi!=segs[i-1][0] else PH
    T.append(round(t,3)); t+=d
total=round(t+TAIL,1)
fc=[f"[0:a]atrim=start={s:.3f}:duration={d:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={max(0,d-0.08):.3f}:d=0.08,adelay={int(t0*1000)}|{int(t0*1000)}[a{i}]" for i,((gi,s,d),t0) in enumerate(zip(segs,T))]
fc.append("".join(f"[a{i}]" for i in range(len(segs)))+f"amix=inputs={len(segs)}:normalize=0,highpass=f=70,deesser=i=0.4,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5,apad=whole_dur={total}[o]")
subprocess.run(["ffmpeg","-v","error","-y","-i","vt.wav","-filter_complex",";".join(fc),"-map","[o]","-t",str(total),"src/voice.wav"],check=True)
ecues=[{"start":T[i],"dur":round(segs[i][2],3),"caps":[P[i][1]]} for i in range(38)]
bounds=[0.0]+[round(x-0.15,2) for x in T[1:]]+[total]
shots=[{"t0":bounds[i],"t1":bounds[i+1],"clip":P[i][2]} for i in range(38)]
S=lambda i: bounds[i]
cta=S(35)
cards=[
 {"t0":S(4),"t1":S(9),"text":"MISSION WRAPS\\NONION & CHIVES · GRAINS\\NGARLIC · CHIA SEED","src":"goodsxfoods.com"},
 {"t0":S(9),"t1":S(14),"text":"QUIX: ORIGINAL 8\" · GARLIC 360g\\NSIGNATURE: WRAP 6\" 360g\\NTORTILLA PLAIN 6\"","src":"goodsxfoods.com"},
 {"t0":S(28),"t1":S(31),"text":"ແຜ່ນຕໍຕີຢາ 100 g\\N≈ 297 kcal","src":"USDA FoodData Central #167535 (ຄ່າສະເລ່ຍທົ່ວໄປ)"},
 {"t0":S(31),"t1":S(33),"text":"ແປ້ງສາລີ (ທົ່ວໄປ)\\Nກວດສ່ວນປະກອບໃນຊອງ","src":"US FDA · Food Allergies"},
 {"t0":round(cta+0.1,2),"t1":total,"text":"goodsxfoods.com\\Nໂທ 020 5544 9973\\Nຂາຍຍົກ · ຂາຍຍ່ອຍ","src":"Mission · Quix · Signature Wraps (goodsxfoods.com)"}]
ed={"total":total,"cta_t0":cta,"cta_pos":"top","cta_dim":0.2,"hook_title":"ແຜ່ນແຣັບ 8 ແບບ","ai_note":"",
 "sound":{"kit":"/home/claude/dana/kit","music":"music-gxf-food-funk.mp3","music_gain":0.3,"ambience_gain":0.3,"auto_sfx":True,"sfx":[{"at":round(cta-1,1),"file":"sfx-twinkle.mp3","gain":0.35}]},
 "shots":shots,"cards":cards,"cues":ecues}
json.dump(ed,open('edit.plan.json','w'),ensure_ascii=False,indent=1)
print("total",total,"cta",cta,"min shot",min(s['t1']-s['t0'] for s in shots),"max",max(s['t1']-s['t0'] for s in shots))
