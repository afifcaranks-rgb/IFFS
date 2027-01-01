package com.iffs.football;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.RectF;
import android.view.MotionEvent;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;

public class MainActivity extends Activity {
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);
        setContentView(new IffsView());
    }

    static class IffsView extends View {
        private final Paint p = new Paint(3);
        private String screen = "menu";
        private float px = 0.5f, py = 0.55f;
        private float joyX, joyY, joyBaseX, joyBaseY;
        private boolean joyActive = false;
        private int scoreHome = 0, scoreAway = 0;
        private long lastTime = System.currentTimeMillis();
        private float playerSpeed = 0.34f;
        private String status = "IFFS FIRST PLAYABLE";
        private final RectF play = new RectF(), settings = new RectF(), controls = new RectF(), back = new RectF();

        IffsView() { super(MainActivity.this); setLayerType(View.LAYER_TYPE_SOFTWARE, null); }

        private void text(Canvas c, String s, float x, float y, float size, int color, boolean bold) {
            p.setColor(color); p.setTextSize(size); p.setTypeface(bold ? android.graphics.Typeface.create("sans-serif", 1) : android.graphics.Typeface.create("sans-serif", 0)); p.setTextAlign(Paint.Align.CENTER); c.drawText(s, x, y, p);
        }
        private void round(Canvas c, RectF r, int color) {
            p.setColor(color); c.drawRoundRect(r, 18, 18, p);
        }
        private RectF button(float cx, float cy, float w, float h) { return new RectF(cx-w/2, cy-h/2, cx+w/2, cy+h/2); }

        @Override protected void onDraw(Canvas c) {
            super.onDraw(c);
            float w=getWidth(), h=getHeight();
            c.drawColor(Color.rgb(7,15,25));
            if (screen.equals("menu")) drawMenu(c,w,h);
            else if (screen.equals("settings")) drawSettings(c,w,h);
            else if (screen.equals("controls")) drawControls(c,w,h);
            else drawMatch(c,w,h);
        }

        private void drawMenu(Canvas c,float w,float h) {
            p.setShader(new android.graphics.LinearGradient(0,0,w,h,Color.rgb(8,28,43),Color.rgb(10,83,57),android.graphics.Shader.TileMode.CLAMP));
            c.drawRect(0,0,w,h,p); p.setShader(null);
            text(c,"IFFS",w/2,h*0.27f,h*0.19f,Color.WHITE,true);
            text(c,"INTERNATIONAL FAN FOOTBALL SIM",w/2,h*0.34f,h*0.035f,Color.rgb(183,220,205),true);
            play.set(button(w/2,h*0.53f,w*0.34f,h*0.12f)); settings.set(button(w/2,h*0.69f,w*0.34f,h*0.12f)); controls.set(button(w/2,h*0.85f,w*0.34f,h*0.12f));
            round(c,play,Color.rgb(32,174,105)); round(c,settings,Color.rgb(27,54,68)); round(c,controls,Color.rgb(27,54,68));
            text(c,"KICK OFF",w/2,h*0.545f,h*0.045f,Color.WHITE,true);
            text(c,"SETTINGS",w/2,h*0.705f,h*0.04f,Color.WHITE,true);
            text(c,"CONTROL GUIDE",w/2,h*0.865f,h*0.04f,Color.WHITE,true);
            text(c,"BETA 0.1  •  ANDROID",w/2,h*0.97f,h*0.025f,Color.LTGRAY,false);
        }

        private void drawSettings(Canvas c,float w,float h) {
            text(c,"SETTINGS",w/2,h*0.2f,h*0.1f,Color.WHITE,true);
            text(c,"PLAYER SPEED",w/2,h*0.42f,h*0.045f,Color.WHITE,true);
            round(c,button(w/2,h*0.57f,w*0.55f,h*0.08f),Color.rgb(35,54,65));
            round(c,button(w/2,h*0.57f,w*0.55f*(playerSpeed/0.65f),h*0.08f),Color.rgb(34,180,112));
            text(c,String.format(java.util.Locale.US,"%.0f%%",playerSpeed/0.65f*100),w/2,h*0.69f,h*0.04f,Color.WHITE,true);
            back.set(button(w/2,h*0.86f,w*0.25f,h*0.11f)); round(c,back,Color.rgb(27,54,68)); text(c,"BACK",w/2,h*0.875f,h*0.04f,Color.WHITE,true);
        }

        private void drawControls(Canvas c,float w,float h) {
            text(c,"CONTROL GUIDE",w/2,h*0.19f,h*0.09f,Color.WHITE,true);
            text(c,"LEFT JOYSTICK  -  MOVE PLAYER",w/2,h*0.39f,h*0.045f,Color.WHITE,true);
            text(c,"PASS  -  SHORT PASS",w/2,h*0.52f,h*0.04f,Color.LTGRAY,false);
            text(c,"SHOOT  -  TAKE A SHOT",w/2,h*0.62f,h*0.04f,Color.LTGRAY,false);
            text(c,"SPRINT  -  RUN FASTER",w/2,h*0.72f,h*0.04f,Color.LTGRAY,false);
            back.set(button(w/2,h*0.88f,w*0.25f,h*0.11f)); round(c,back,Color.rgb(27,54,68)); text(c,"BACK",w/2,h*0.895f,h*0.04f,Color.WHITE,true);
        }

        private void drawMatch(Canvas c,float w,float h) {
            c.drawColor(Color.rgb(18,78,48));
            p.setColor(Color.rgb(30,130,70)); for(int i=0;i<8;i++){ if(i%2==0)c.drawRect(i*w/8,0,(i+1)*w/8,h,p); }
            p.setColor(Color.WHITE); p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(3);
            c.drawRect(w*0.08f,h*0.08f,w*0.92f,h*0.92f,p); c.drawLine(w/2,h*0.08f,w/2,h*0.92f,p); c.drawCircle(w/2,h/2,h*0.14f,p);
            c.drawRect(w*0.08f,h*0.3f,w*0.2f,h*0.7f,p); c.drawRect(w*0.8f,h*0.3f,w*0.92f,h*0.7f,p); p.setStyle(Paint.Style.FILL);
            round(c,new RectF(w*0.39f,8,w*0.61f,h*0.12f),Color.rgb(5,20,20));
            text(c,scoreHome+"  -  "+scoreAway,w/2,h*0.085f,h*0.055f,Color.WHITE,true);
            p.setColor(Color.rgb(255,255,255)); c.drawCircle(px*w,py*h,h*0.025f,p);
            p.setColor(Color.rgb(245,190,55)); c.drawCircle(px*w,py*h-h*0.04f,h*0.018f,p);
            p.setColor(Color.WHITE); c.drawCircle(w*0.72f,h*0.48f,h*0.012f,p);
            p.setColor(Color.argb(100,255,255,255)); c.drawCircle(w*0.16f,h*0.78f,h*0.11f,p); c.drawCircle(joyX,joyY,h*0.035f,p);
            round(c,button(w*0.83f,h*0.72f,w*0.12f,h*0.14f),Color.rgb(205,60,48)); text(c,"SHOOT",w*0.83f,h*0.73f,h*0.032f,Color.WHITE,true);
            round(c,button(w*0.69f,h*0.83f,w*0.1f,h*0.11f),Color.rgb(38,130,210)); text(c,"PASS",w*0.69f,h*0.84f,h*0.03f,Color.WHITE,true);
            round(c,button(w*0.91f,h*0.48f,w*0.1f,h*0.1f),Color.rgb(210,145,35)); text(c,"SPRINT",w*0.91f,h*0.49f,h*0.025f,Color.WHITE,true);
            back.set(new RectF(12,12,w*0.12f,h*0.1f)); round(c,back,Color.argb(190,10,25,30)); text(c,"MENU",w*0.06f+8,h*0.075f,h*0.03f,Color.WHITE,true);
            text(c,status,w/2,h*0.97f,h*0.025f,Color.WHITE,true);
        }

        @Override public boolean onTouchEvent(MotionEvent e) {
            float x=e.getX(),y=e.getY(),w=getWidth(),h=getHeight();
            if(e.getAction()==MotionEvent.ACTION_DOWN) {
                if(screen.equals("menu")) {
                    if(play.contains(x,y)){screen="match";status="MATCH STARTED";}
                    else if(settings.contains(x,y))screen="settings";
                    else if(controls.contains(x,y))screen="controls";
                } else if(screen.equals("settings")) {
                    if(back.contains(x,y))screen="menu"; else if(y>h*.48f&&y<h*.65f)playerSpeed=Math.max(.12f,Math.min(.65f,(x/w)*.65f));
                } else if(screen.equals("controls")) { if(back.contains(x,y))screen="menu"; }
                else {
                    if(back.contains(x,y)){screen="menu";joyActive=false;}
                    else if(x<w*.3f&&y>h*.55f){joyActive=true;joyBaseX=x;joyBaseY=y;joyX=x;joyY=y;}
                    else if(x>w*.76f&&y>h*.6f){status="SHOT!";px=Math.min(.85f,px+.04f);}
                    else if(x>w*.61f&&y>h*.75f){status="PASS!";}
                    else if(x>w*.84f&&y>h*.4f){status="SPRINTING";}
                }
                invalidate(); return true;
            }
            if(e.getAction()==MotionEvent.ACTION_MOVE&&screen.equals("match")&&joyActive) {
                joyX=x;joyY=y;float dx=x-joyBaseX,dy=y-joyBaseY;float len=(float)Math.sqrt(dx*dx+dy*dy);if(len>55){dx=dx/len*55;dy=dy/len*55;}
                px=Math.max(.1f,Math.min(.9f,px+dx/w*playerSpeed));py=Math.max(.12f,Math.min(.88f,py+dy/h*playerSpeed));invalidate();return true;
            }
            if(e.getAction()==MotionEvent.ACTION_UP||e.getAction()==MotionEvent.ACTION_CANCEL){joyActive=false;invalidate();return true;}
            return true;
        }
    }
}
