extends RefCounted
# Sustained frame cost controls the 3D scale. Geometric AA is never disabled
# while moving. The HUD is a separate, full-resolution canvas.
const STEPS = [[.60,.68,.76,.84,.92],[.64,.72,.80,.88,.94,1.0],[.74,.82,.90,1.0]]
var profile:=1
var level:=4
var scale_value:=.94
var settle:=2.
var window:=0.
var frames:=0
var late:=0
var trend:=0
func configure(quality:int)->void:
 profile=clampi(quality,0,2)
 level=[2,4,3][profile]
 scale_value=STEPS[profile][level]
 pause()
func pause()->void:
 settle=2.
 window=0.
 frames=0
 late=0
 trend=0
func feed(delta:float)->bool:
 if delta<=0.: return false
 if delta>.5:
  pause()
  return false
 if settle>0.:
  settle-=delta
  return false
 window+=minf(delta,.12)
 frames+=1
 if delta>.0205: late+=1
 if window<1.: return false
 var mean:=window/frames
 var late_ratio:=float(late)/frames
 frames=0
 late=0
 window=0.
 if mean>.020 and late_ratio>.28:
  trend=mini(0,trend)-1
 elif mean<.0178 and late_ratio<.12:
  trend=maxi(0,trend)+1
 else:
  trend=0
 var next:=level
 if trend<=-2: next=maxi(0,level-1)
 elif trend>=4: next=mini(STEPS[profile].size()-1,level+1)
 if next==level:
  trend=clampi(trend,-2,4)
  return false
 level=next
 scale_value=STEPS[profile][level]
 pause()
 return true
# Limit full-resolution buffers to mobile-appropriate widths. The sample scale
# handles sustained GPU/CPU load after the world is running.
func target_size(screen_size:Vector2)->Vector2i:
 var width:=clampf(ceilf(screen_size.x),720.,[840.,1080.,1440.][profile])
 return Vector2i(roundi(width),maxi(2,roundi(width*screen_size.y/maxf(1.,screen_size.x))))
