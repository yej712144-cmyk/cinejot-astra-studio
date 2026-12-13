"""Write contiguous shot ranges plus intentional audio moments. Times are rounded from frame boundaries."""
import csv
CUES={
'bay':[(0,'环境','海风与和弦'),(1.65,'拟音','车轮节奏进入'),(2,'铃声','第一声到站铃'),(2.5,'铃声','第二声到站铃'),(5.2,'声像','车轮声像经过中央附近'),(7.6,'铃声','远景尾句')],
'flight':[(1.8,'滑音','星星下落'),(3.66,'铃声','触爪'),(3.78,'铃声','缓冲回弹'),(5.04,'铃声','星星闪亮'),(6.75,'滑音','蓄力'),(7.09,'铃声','抛出'),(8.85,'铃声','回到天空'),(10.42,'铃声','窗灯亮起后的余韵')],
'note':[(1.52,'点按','进入详情'),(3.92,'点按','加入收藏'),(5.64,'点按','返回列表'),(6.18,'点按','打开花笺集'),(6.42,'铃声','确认新条目')],
'pulse':[(0,'段落','粒子环'),(3.4,'过渡','噪声渐强'),(4,'段落','扭转曲面'),(7.2,'过渡','第二次渐强'),(8,'段落','花瓣扩散')],
'court':[(.85,'击球','模拟球离拍'),(2.85,'触地','第一次落地'),(4.15,'滑音','斜向擦镜'),(7.1,'触地','俯视慢放触地'),(7.38,'铃声','标尺展开'),(7.5,'铃声','界内标记落位')]}
def tc(t):return f'00:00:{t//1000:02d}.{t%1000:03d}'
def write_timing(name,out,p,custom_music=False):
    fps=p['fps'];idx=0
    with (out/'storyboard.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['shot_id','start_time','end_time','duration_seconds','first_frame','frames','action'])
        for s in p['shots']:
            a,b=round(idx*1000/fps),round((idx+s['frames'])*1000/fps)
            w.writerow([s['id'],tc(a),tc(b),f'{(b-a)/1000:.3f}',idx,s['frames'],s['note']])
            idx+=s['frames']
    with (out/'cues.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['cue_id','start_time','end_time','event_type','action','nearest_frame','frame_offset_ms'])
        for j,(t,kind,note) in enumerate(CUES[name],1):
            if custom_music and kind!='段落':continue
            if custom_music:kind='视觉段落'
            ms=round(t*1000);i=round(t*fps)
            w.writerow([f'A{j:02}',tc(ms),tc(ms),kind,note,i,round(i*1000/fps-ms,2)])
