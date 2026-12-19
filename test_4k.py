import capture, clicker
from unittest.mock import patch
from PIL import Image

def test_4k_input():
    box = dict(left=-3840, top=40, width=3840, height=2160)
    with patch.object(clicker, "game", return_value=(1,box,True)), patch.object(clicker,"send",return_value=1), patch.object(clicker,"move_to",return_value=1) as move, patch.object(clicker,"pos"), patch.object(clicker.time,"sleep"):
        for op in ("click","move","drag"):
            result = clicker.handle(dict(op=op,x=960,y=540,x2=1919,y2=1079))
            assert result["target"] == (-1920,1120)
        move.assert_called_with(-2,2198)
        assert not clicker.handle(dict(op="click",x=1920,y=0))["ok"]

def test_4k_frame(tmp_path):
    box = dict(left=0,top=0,width=3840,height=2160)
    def frame(path):
        im=Image.new("RGB",(3840,2160))
        im.paste("white",(1920,1080,1922,1082))
        im.save(path)
        return True
    with patch.object(capture,"find_window",return_value=1), patch.object(capture.u,"IsIconic",return_value=0), patch.object(capture.u,"GetForegroundWindow",return_value=2), patch.object(capture,"client_rect",return_value=box), patch.object(capture,"bg_shot",side_effect=frame):
        path,_=capture.grab(tmp_path/"test.png")
        with Image.open(path) as im:
            assert im.size==(1920,1080) and im.getpixel((960,540))==(255,255,255)

def test_shop_subtitles(tmp_path):
    import look
    path=tmp_path/'shop.png'
    Image.new('L',(1920,1080),180).save(path)
    box=dict(left=0,top=0,width=3840,height=2160)
    for label,dialog,expected in [('下一回合',False,True),('下回合',False,False),('下一回合',True,False)]:
        lines=[dict(t=t,cx=0,cy=0) for t in ['桌边服务','购买']+(['确认'] if dialog else [])]
        with patch.object(look,'ocr',return_value=[dict(t=label)]):
            look.recover_shop_button(lines,path,box)
        assert any(l['t']=='下一回合' and (l['cx'],l['cy'])==(1203,967) for l in lines)==expected

def test_muted_feather():
    import cv2, numpy as np, recog
    hsv = np.zeros((150,110,3), dtype=np.uint8)
    hsv[60:63,20:60]=(82,71,134)
    assert recog.suit(cv2.cvtColor(hsv,cv2.COLOR_HSV2RGB),0,0)==('?',0)
    hsv[60:90,20:60]=(82,71,134)
    assert recog.suit(cv2.cvtColor(hsv,cv2.COLOR_HSV2RGB),0,0)==('F',1)
    hsv[60:90,20:60]=(110,71,134)
    assert recog.suit(cv2.cvtColor(hsv,cv2.COLOR_HSV2RGB),0,0)==('?',0)
