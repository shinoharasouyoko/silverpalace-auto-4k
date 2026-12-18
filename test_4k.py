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
