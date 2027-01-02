package com.iffs.football;

import android.content.Context;
import android.opengl.GLSurfaceView;
import android.opengl.GLES20;
import android.opengl.Matrix;
import android.view.MotionEvent;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.FloatBuffer;
import java.nio.ShortBuffer;
import java.util.Locale;
import javax.microedition.khronos.egl.EGLConfig;
import javax.microedition.khronos.opengles.GL10;

public class Iffs3DView extends GLSurfaceView {
    private final GameRenderer renderer;
    private float downX,downY,lastX,lastY;
    private boolean moving=false;
    public Iffs3DView(Context context){
        super(context); setEGLContextClientVersion(2);
        renderer=new GameRenderer(); setRenderer(renderer);
        setRenderMode(GLSurfaceView.RENDERMODE_CONTINUOUSLY);
    }
    @Override public boolean onTouchEvent(MotionEvent e){
        float x=e.getX(),y=e.getY(),w=getWidth(),h=getHeight();
        if(e.getAction()==MotionEvent.ACTION_DOWN){
            downX=lastX=x;downY=lastY=y;moving=(x<w*.34f&&y>h*.48f);
            if(!moving){
                if(x>w*.76f&&y>h*.58f) renderer.kick();
                else if(x>w*.62f&&y>h*.72f) renderer.pass();
                else if(x<w*.18f&&y<h*.16f) renderer.reset();
            }
            return true;
        }
        if(e.getAction()==MotionEvent.ACTION_MOVE&&moving){
            float dx=(x-lastX)/w,dy=(y-lastY)/h;
            renderer.move(dx*5f,-dy*5f);lastX=x;lastY=y;return true;
        }
        if(e.getAction()==MotionEvent.ACTION_UP||e.getAction()==MotionEvent.ACTION_CANCEL){moving=false;return true;}
        return true;
    }

    static class GameRenderer implements Renderer {
        private final float[] view=new float[16],proj=new float[16],vp=new float[16],model=new float[16],mvp=new float[16];
        private int program,pos,color,light;
        private FloatBuffer cube;
        private float playerX=0,playerZ=4,ballX=.35f,ballZ=3.3f,ballVX=0,ballVZ=0;
        private float keeperX=0,refereeX=7f;
        private long last=System.nanoTime();
        private int score=0;
        private static final float[] V={
          -0.5f,-0.5f,-0.5f, 0.5f,-0.5f,-0.5f, 0.5f,0.5f,-0.5f, -0.5f,0.5f,-0.5f,
          -0.5f,-0.5f,0.5f, 0.5f,-0.5f,0.5f, 0.5f,0.5f,0.5f, -0.5f,0.5f,0.5f
        };
        private static final short[] IDX={0,1,2,0,2,3,4,6,5,4,7,6,0,4,5,0,5,1,3,2,6,3,6,7,1,5,6,1,6,2,0,3,7,0,7,4};
        private ShortBuffer indices;
        GameRenderer(){
            ByteBuffer vb=ByteBuffer.allocateDirect(V.length*4).order(ByteOrder.nativeOrder());cube=vb.asFloatBuffer();cube.put(V).position(0);
            ByteBuffer ib=ByteBuffer.allocateDirect(IDX.length*2).order(ByteOrder.nativeOrder());indices=ib.asShortBuffer();indices.put(IDX).position(0);
        }
        @Override public void onSurfaceCreated(GL10 gl,EGLConfig cfg){
            GLES20.glClearColor(.42f,.68f,.88f,1);GLES20.glEnable(GLES20.GL_DEPTH_TEST);
            String vs="attribute vec3 aPos; uniform mat4 uMVP; void main(){gl_Position=uMVP*vec4(aPos,1.0);}";
            String fs="precision mediump float; uniform vec4 uColor; void main(){gl_FragColor=uColor;}";
            int v=shader(GLES20.GL_VERTEX_SHADER,vs),f=shader(GLES20.GL_FRAGMENT_SHADER,fs);
            program=GLES20.glCreateProgram();GLES20.glAttachShader(program,v);GLES20.glAttachShader(program,f);GLES20.glLinkProgram(program);
            pos=GLES20.glGetAttribLocation(program,"aPos");color=GLES20.glGetUniformLocation(program,"uColor");light=GLES20.glGetUniformLocation(program,"uMVP");
        }
        private int shader(int type,String src){int s=GLES20.glCreateShader(type);GLES20.glShaderSource(s,src);GLES20.glCompileShader(s);return s;}
        @Override public void onSurfaceChanged(GL10 gl,int w,int h){GLES20.glViewport(0,0,w,h);Matrix.perspectiveM(proj,0,55f,(float)w/Math.max(1,h),.1f,100f);}
        @Override public void onDrawFrame(GL10 gl){
            GLES20.glClear(GLES20.GL_COLOR_BUFFER_BIT|GLES20.GL_DEPTH_BUFFER_BIT);
            float dt=Math.min(.05f,(System.nanoTime()-last)/1e9f);last=System.nanoTime();
            ballX+=ballVX*dt;ballZ+=ballVZ*dt;ballVX*=.985f;ballVZ*=.985f;
            if(Math.abs(ballX)>10){ballX=Math.signum(ballX)*10;ballVX*=-.5f;}
            if(ballZ < -18 && ballZ > -22 && Math.abs(ballX-keeperX)<1.65f){
                ballZ=-17.2f; ballVZ=5.5f; ballVX=(ballX-keeperX)*2.2f;
            }
            if(ballZ< -22){score++;ballZ=2;ballX=0;ballVZ=0;}
            Matrix.setLookAtM(view,0,playerX*.48f,8.2f,playerZ+10.5f,playerX*.30f,0,-8.5f,0,1,0);
            Matrix.multiplyMM(vp,0,proj,0,view,0);
            // Stadium, pitch and markings
            draw(0,-.35f,-5,24,.5f,42,.12f,.42f,.19f);
            // Low side stands stay outside the touchlines so they cannot cover the pitch.
            draw(-11.2f,.65f,-5,.65f,1.3f,38,.22f,.25f,.3f);
            draw(11.2f,.65f,-5,.65f,1.3f,38,.22f,.25f,.3f);
            draw(0,.01f,-5,20,.04f,38,.16f,.52f,.22f);
            draw(0,.04f,-5,20,.025f,.12f,1,1,1);
            draw(0,.04f,-5, .12f,.025f,38,1,1,1);
            draw(0,.05f,13,20,.025f,.12f,1,1,1);
            draw(0,.05f,-23,20,.025f,.12f,1,1,1);
            draw(0,.05f,-5, .12f,.025f,38,1,1,1);
            draw(-5,.05f,12, .12f,.025f,10,1,1,1);draw(5,.05f,12,.12f,.025f,10,1,1,1);
            draw(-5,.05f,-22,.12f,.025f,10,1,1,1);draw(5,.05f,-22,.12f,.025f,10,1,1,1);
            // Goals and visible net
            goal(-22f);
            for(int i=0;i<=8;i++){float nx=-3f+i*.75f;draw(nx,.8f,-21.75f,.018f,1.55f,.018f,.82f,.88f,.9f);}
            for(int j=0;j<=4;j++){float ny=.15f+j*.36f;draw(0,ny,-21.75f,3f,.018f,.018f,.82f,.88f,.9f);}
            // Goalkeeper AI follows the ball near the penalty area.
            if(ballZ < -9f) keeperX += (Math.max(-2.45f,Math.min(2.45f,ballX))-keeperX)*Math.min(1f,dt*3.2f);
            else keeperX += (0-keeperX)*Math.min(1f,dt*1.4f);
            human(keeperX,-20.7f,.9f,.12f,.12f);
            // Referee uses a yellow shirt.
            human(refereeX,-2f,.95f,.72f,.08f);
            // Outfield players and controlled player.
            human(playerX,playerZ,0.12f,.35f,.9f);
            human(-2,-3,.8f,.15f,.18f);human(2,-7,.8f,.15f,.18f);human(-3,-14,.8f,.15f,.18f);
            draw(ballX,.22f,ballZ,.38f,.38f,.38f,.98f,.98f,.94f);
        }
        private void goal(float z){draw(-3,.8f,z,.12f,1.6f,.12f,1,1,1);draw(3,.8f,z,.12f,1.6f,.12f,1,1,1);draw(0,1.6f,z,6,.12f,.12f,1,1,1);}
        private void human(float x,float z,float r,float g,float b){
            draw(x,.85f,z,.75f,1.15f,.42f,r,g,b);
            draw(x,1.62f,z,.42f,.42f,.42f,.68f,.45f,.3f);
            draw(x-.2f,.22f,z,.2f,.75f,.23f,.08f,.12f,.2f);
            draw(x+.2f,.22f,z,.2f,.75f,.23f,.08f,.12f,.2f);
            draw(x-.48f,.82f,z,.18f,.85f,.2f,r*.8f,g*.8f,b*.8f);
            draw(x+.48f,.82f,z,.18f,.85f,.2f,r*.8f,g*.8f,b*.8f);
        }
        private void draw(float x,float y,float z,float sx,float sy,float sz,float r,float g,float b){
            Matrix.setIdentityM(model,0);Matrix.translateM(model,0,x,y,z);Matrix.scaleM(model,0,sx,sy,sz);Matrix.multiplyMM(mvp,0,vp,0,model,0);
            GLES20.glUseProgram(program);GLES20.glUniformMatrix4fv(light,1,false,mvp,0);GLES20.glUniform4f(color,r,g,b,1);
            GLES20.glEnableVertexAttribArray(pos);GLES20.glVertexAttribPointer(pos,3,GLES20.GL_FLOAT,false,0,cube);
            GLES20.glDrawElements(GLES20.GL_TRIANGLES,IDX.length,GLES20.GL_UNSIGNED_SHORT,indices);GLES20.glDisableVertexAttribArray(pos);
        }
        synchronized void move(float x,float z){playerX=Math.max(-8,Math.min(8,playerX+x));playerZ=Math.max(-18,Math.min(10,playerZ+z));}
        synchronized void kick(){ballVX=(ballX-playerX)*1.4f;ballVZ=-13f;}
        synchronized void pass(){ballVX=(ballX-playerX)*1.2f;ballVZ=-5f;}
        synchronized void reset(){playerX=0;playerZ=4;ballX=.35f;ballZ=3.3f;ballVX=ballVZ=0;}
    }
}