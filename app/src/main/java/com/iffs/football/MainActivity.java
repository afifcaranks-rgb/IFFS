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
import android.net.Uri;
import android.media.MediaPlayer;
import android.widget.VideoView;
import android.widget.FrameLayout;

public class MainActivity extends Activity {
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);
        playStartupLoadingVideo();
    }

    private void playStartupLoadingVideo() {
        FrameLayout root = new FrameLayout(this);
        VideoView video = new VideoView(this);
        video.setLayoutParams(new FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT,
            FrameLayout.LayoutParams.MATCH_PARENT
        ));
        video.setKeepScreenOn(true);
        root.addView(video);
        LoadingOverlay overlay = new LoadingOverlay();
        root.addView(overlay, new FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT,
            FrameLayout.LayoutParams.MATCH_PARENT
        ));
        setContentView(root);
        video.setVideoURI(Uri.parse("android.resource://" + getPackageName() + "/" + R.raw.iffs_loading));
        video.setOnPreparedListener(mp -> {
            mp.setLooping(false);
            video.start();
            overlay.begin();
        });
        video.setOnCompletionListener(mp -> setContentView(new IffsView()));
        video.setOnErrorListener((mp, what, extra) -> {
            setContentView(new IffsView());
            return true;
        });
    }

    private class LoadingOverlay extends View {
        private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private long started;
        private boolean active = false;
        LoadingOverlay() { super(MainActivity.this); setLayerType(View.LAYER_TYPE_SOFTWARE, null); }
        void begin() { started = System.currentTimeMillis(); active = true; invalidate(); }
        @Override protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            if (!active) return;
            float w = getWidth(), h = getHeight();
            float progress = Math.min(1f, (System.currentTimeMillis() - started) / 5000f);
            paint.setColor(Color.argb(155, 2, 10, 17));
            canvas.drawRoundRect(w*.30f, h*.78f, w*.70f, h*.98f, 18, 18, paint);
            paint.setTypeface(android.graphics.Typeface.create("sans-serif", android.graphics.Typeface.BOLD));
            paint.setTextAlign(Paint.Align.CENTER);
            paint.setTextSize(h*.055f);
            paint.setColor(Color.WHITE);
            canvas.drawText("IFFS", w*.5f, h*.845f, paint);
            paint.setTextSize(h*.022f);
            paint.setColor(Color.rgb(190,220,205));
            canvas.drawText("PREPARING MATCHDAY", w*.5f, h*.885f, paint);
            float left=w*.36f, right=w*.64f, top=h*.915f, bottom=h*.932f;
            paint.setColor(Color.argb(100,255,255,255));
            canvas.drawRoundRect(left,top,right,bottom,8,8,paint);
            paint.setColor(Color.rgb(45,210,135));
            canvas.drawRoundRect(left,top,left+(right-left)*progress,bottom,8,8,paint);
            paint.setTextSize(h*.017f);
            paint.setColor(Color.WHITE);
            canvas.drawText((int)(progress*100)+"%",w*.5f,h*.963f,paint);
            if (progress < 1f) postInvalidateDelayed(33);
        }
    }

    class IffsView extends View {
        private final Paint p = new Paint(3);
        private String screen = "menu";
        private int formationIndex = 0, selectedPlayer = 0;
        private final String[] formations = {"4-3-3", "4-2-3-1", "4-4-2"};
        private final String[] playerNames = {"RAKA", "DION", "FARIS", "BIMA", "ALDI", "REZA", "NABIL", "ILHAM", "KEVIN", "FAJAR", "ARYA"};
        private final int[] playerRatings = {89, 84, 86, 82, 85, 88, 87, 83, 90, 85, 88};
        private final String[] playerPositions = {"GK", "RB", "CB", "CB", "LB", "CDM", "CM", "CM", "RW", "ST", "LW"};
        private long introStart = System.currentTimeMillis();
        private long uiAnimStart = System.currentTimeMillis();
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
            if (screen.equals("intro")) drawIntro(c,w,h);
            else if (screen.equals("menu")) drawMenu(c,w,h);
            else if (screen.equals("settings")) drawSettings(c,w,h);
            else if (screen.equals("controls")) drawControls(c,w,h);
            else if (screen.equals("squad")) drawSquad(c,w,h);
            else drawMatch(c,w,h);
        }

        private void drawIntro(Canvas c,float w,float h) {
            float t=(System.currentTimeMillis()-introStart)/1000f;
            if(t>=4.5f){screen="menu";invalidate();return;}
            c.drawColor(Color.rgb(3,10,17));
            p.setShader(new android.graphics.LinearGradient(0,h*.2f,0,h,Color.rgb(12,30,42),Color.rgb(8,90,48),android.graphics.Shader.TileMode.CLAMP));
            c.drawRect(0,h*.2f,w,h,p);p.setShader(null);
            // Stadium stands and floodlights
            p.setColor(Color.rgb(18,35,48));c.drawRect(0,h*.16f,w,h*.52f,p);
            for(int i=0;i<95;i++){float x=(i%19)*w/19f+w/38f;float y=h*.23f+(i/19)*h*.055f;
                p.setColor(i%3==0?Color.rgb(235,75,55):(i%3==1?Color.rgb(235,235,225):Color.rgb(45,145,220)));
                c.drawCircle(x,y,h*.008f,p);c.drawRect(x-h*.005f,y+h*.008f,x+h*.005f,y+h*.03f,p);}
            p.setColor(Color.WHITE);c.drawCircle(w*.12f,h*.12f,h*.035f,p);c.drawCircle(w*.88f,h*.12f,h*.035f,p);
            // Tunnel opening
            p.setColor(Color.rgb(5,12,18));c.drawRoundRect(w*.34f,h*.13f,w*.66f,h*.72f,30,30,p);
            p.setColor(Color.rgb(28,42,49));c.drawRoundRect(w*.38f,h*.18f,w*.62f,h*.7f,20,20,p);
            p.setColor(Color.rgb(13,24,30));c.drawRect(w*.42f,h*.22f,w*.58f,h*.68f,p);
            // Player walks out of tunnel
            float progress=Math.min(1f,t/3.5f), y=h*(.48f+progress*.22f), x=w*.5f;
            p.setColor(Color.rgb(22,27,35));c.drawOval(x-w*.035f,y+h*.13f,x+w*.035f,y+h*.16f,p);
            p.setColor(Color.rgb(245,245,238));c.drawRoundRect(x-w*.025f,y-h*.02f,x+w*.025f,y+h*.09f,8,8,p);
            p.setColor(Color.rgb(35,45,65));c.drawRect(x-w*.02f,y+h*.08f,x-w*.003f,y+h*.15f,p);c.drawRect(x+w*.003f,y+h*.08f,x+w*.02f,y+h*.15f,p);
            p.setColor(Color.rgb(185,125,85));c.drawCircle(x,y-h*.045f,h*.022f,p);
            p.setColor(Color.rgb(25,20,18));c.drawArc(x-h*.022f,y-h*.07f,x+h*.022f,y-h*.025f,180,180,true,p);
            float alpha=Math.min(1f,t/1.2f);
            p.setColor(Color.argb((int)(255*alpha),255,255,255));
            text(c,"IFFS",w*.5f,h*.86f,h*.12f,Color.WHITE,true);
            text(c,"THE GAME STARTS HERE",w*.5f,h*.92f,h*.027f,Color.rgb(185,220,202),true);
            text(c,"TAP TO SKIP",w*.5f,h*.975f,h*.02f,Color.LTGRAY,false);
            postInvalidateDelayed(33);
        }

        private void drawMenu(Canvas c,float w,float h) {
            float t=(System.currentTimeMillis()-uiAnimStart)/1000f;
            float pulse=1f+0.025f*(float)Math.sin(t*2.4f);
            p.setShader(new android.graphics.LinearGradient(0,0,w,h,Color.rgb(8,28,43),Color.rgb(10,83,57),android.graphics.Shader.TileMode.CLAMP));
            c.drawRect(0,0,w,h,p); p.setShader(null);
            // Slow moving ambient light band
            p.setShader(new android.graphics.LinearGradient((float)((Math.sin(t*.45f)+1)*.5f*w-w*.25f),0,(float)((Math.sin(t*.45f)+1)*.5f*w+w*.25f),h,
                new int[]{Color.TRANSPARENT,Color.argb(24,100,255,180),Color.TRANSPARENT},null,android.graphics.Shader.TileMode.CLAMP));
            c.drawRect(0,0,w,h,p);p.setShader(null);
            text(c,"IFFS",w/2,h*0.27f,h*0.19f*pulse,Color.WHITE,true);
            text(c,"INTERNATIONAL FAN FOOTBALL SIM",w/2,h*0.34f,h*0.035f,Color.rgb(183,220,205),true);
            play.set(button(w/2,h*0.48f,w*0.34f,h*0.105f)); settings.set(button(w/2,h*0.62f,w*0.34f,h*0.10f)); controls.set(button(w/2,h*0.89f,w*0.34f,h*0.10f));
            round(c,play,Color.rgb(32,174,105)); round(c,settings,Color.rgb(27,54,68)); round(c,controls,Color.rgb(27,54,68));
            p.setColor(Color.argb(35+(int)(25*(1+Math.sin(t*3))),255,255,255));p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(2);c.drawRoundRect(play,18,18,p);p.setStyle(Paint.Style.FILL);
            text(c,"KICK OFF",w/2,h*0.495f,h*0.04f,Color.WHITE,true);
            text(c,"SETTINGS",w/2,h*0.635f,h*0.038f,Color.WHITE,true);
            RectF squadButton=button(w/2,h*0.755f,w*0.34f,h*0.10f); round(c,squadButton,Color.rgb(28,105,75)); text(c,"SQUAD & FORMATION",w/2,h*0.77f,h*0.035f,Color.WHITE,true);
            postInvalidateDelayed(33);
            text(c,"CONTROL GUIDE",w/2,h*0.905f,h*0.035f,Color.WHITE,true);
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

        private void drawSquad(Canvas c,float w,float h) {
            c.drawColor(Color.rgb(7,17,27));
            text(c,"TEAM MANAGEMENT",w*.5f,h*.09f,h*.065f,Color.WHITE,true);
            text(c,"STARTING XI  •  IFFS UNITED",w*.5f,h*.16f,h*.027f,Color.rgb(160,205,185),true);
            float left=w*.035f, top=h*.21f, right=w*.57f, bottom=h*.94f;
            p.setColor(Color.rgb(20,105,61)); c.drawRoundRect(left,top,right,bottom,18,18,p);
            p.setColor(Color.rgb(30,130,73)); for(int i=0;i<6;i+=2)c.drawRect(left,top+(bottom-top)*i/6f,right,top+(bottom-top)*(i+1)/6f,p);
            p.setColor(Color.argb(190,255,255,255));p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(2);
            c.drawRect(left+12,top+12,right-12,bottom-12,p);c.drawLine((left+right)/2,top+12,(left+right)/2,bottom-12,p);c.drawCircle((left+right)/2,(top+bottom)/2,(right-left)*.12f,p);p.setStyle(Paint.Style.FILL);
            float[][] pos;
            if(formationIndex==0) pos=new float[][]{{.5f,.91f},{.18f,.72f},{.39f,.77f},{.61f,.77f},{.82f,.72f},{.34f,.55f},{.5f,.59f},{.66f,.55f},{.18f,.34f},{.5f,.27f},{.82f,.34f}};
            else if(formationIndex==1) pos=new float[][]{{.5f,.91f},{.18f,.72f},{.39f,.77f},{.61f,.77f},{.82f,.72f},{.38f,.61f},{.62f,.61f},{.5f,.43f},{.2f,.32f},{.5f,.25f},{.8f,.32f}};
            else pos=new float[][]{{.5f,.91f},{.18f,.72f},{.39f,.77f},{.61f,.77f},{.82f,.72f},{.2f,.52f},{.4f,.52f},{.6f,.52f},{.8f,.52f},{.37f,.29f},{.63f,.29f}};
            float anim=(System.currentTimeMillis()-uiAnimStart)/1000f;
            for(int i=0;i<11;i++){
                float x=left+pos[i][0]*(right-left), y=top+pos[i][1]*(bottom-top);
                p.setColor(i==selectedPlayer?Color.rgb(255,190,55):Color.rgb(240,245,240));c.drawCircle(x,y,h*.026f,p);
                p.setColor(Color.rgb(20,70,48));p.setTextSize(h*.022f);p.setTextAlign(Paint.Align.CENTER);p.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);c.drawText(""+(i+1),x,y+h*.008f,p);
            }
            text(c,"FORMATION",w*.78f,h*.24f,h*.035f,Color.LTGRAY,true);
            RectF prev=button(w*.65f,h*.30f,w*.07f,h*.075f), next=button(w*.91f,h*.30f,w*.07f,h*.075f);
            round(c,prev,Color.rgb(34,57,69));round(c,next,Color.rgb(34,57,69));
            text(c,"‹",w*.65f,h*.315f,h*.06f,Color.WHITE,true);text(c,"›",w*.91f,h*.315f,h*.06f,Color.WHITE,true);
            text(c,formations[formationIndex],w*.78f,h*.315f,h*.045f,Color.rgb(90,225,155),true);
            text(c,"PLAYER CARDS",w*.78f,h*.405f,h*.035f,Color.WHITE,true);
            for(int i=0;i<6;i++){
                int idx=(i+selectedPlayer)%11; float enter=Math.min(1f,Math.max(0f,(anim-i*.10f)/.45f)); float cy=h*(.49f+i*.073f);
                c.save();c.translate((1-enter)*w*.08f,0);p.setAlpha((int)(255*enter));
                RectF card=new RectF(w*.61f,cy-h*.029f,w*.96f,cy+h*.029f);
                round(c,card,idx==selectedPlayer?Color.rgb(39,91,72):Color.rgb(24,39,51));
                p.setColor(Color.rgb(215,180,85));c.drawRoundRect(w*.625f,cy-h*.022f,w*.665f,cy+h*.022f,5,5,p);
                text(c,""+playerRatings[idx],w*.645f,cy+h*.009f,h*.022f,Color.rgb(12,27,22),true);
                p.setTextAlign(Paint.Align.LEFT);text(c,playerPositions[idx]+"  "+playerNames[idx],w*.69f,cy+h*.009f,h*.025f,Color.WHITE,true);
                p.setAlpha(255);c.restore();
            }
            postInvalidateDelayed(33);
            text(c,"Tap a player marker or card to select",w*.78f,h*.965f,h*.021f,Color.LTGRAY,false);
            back.set(new RectF(12,10,w*.12f,h*.105f));round(c,back,Color.rgb(27,54,68));text(c,"BACK",w*.06f+8,h*.075f,h*.026f,Color.WHITE,true);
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
                if(screen.equals("intro")) {screen="menu";}
                else if(screen.equals("menu")) {
                    if(play.contains(x,y)){setContentView(new Iffs3DView(MainActivity.this));return true;}
                    else if(settings.contains(x,y))screen="settings";
                    else if(controls.contains(x,y))screen="controls";
                    else if(y>h*.70f&&y<h*.82f)screen="squad";
                } else if(screen.equals("settings")) {
                    if(back.contains(x,y))screen="menu"; else if(y>h*.48f&&y<h*.65f)playerSpeed=Math.max(.12f,Math.min(.65f,(x/w)*.65f));
                } else if(screen.equals("controls")) { if(back.contains(x,y))screen="menu"; }
                else if(screen.equals("squad")) {
                    if(back.contains(x,y))screen="menu";
                    else if(y>h*.255f&&y<h*.35f&&x>w*.60f)formationIndex=(formationIndex+(x>w*.78f?1:2))%3;
                    else if(x>w*.60f&&y>h*.45f&&y<h*.91f)selectedPlayer=Math.max(0,Math.min(10,(int)((y/h-.46f)/.073f)));
                    else if(x<w*.58f&&y>h*.20f)selectedPlayer=(selectedPlayer+1)%11;
                }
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
