package com.iffs.football;

import android.content.Context;
import android.opengl.GLSurfaceView;
import android.opengl.GLES20;
import android.opengl.Matrix;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.FloatBuffer;
import java.nio.ShortBuffer;
import javax.microedition.khronos.egl.EGLConfig;
import javax.microedition.khronos.opengles.GL10;

public class Iffs3DIntroView extends GLSurfaceView {
    public Iffs3DIntroView(Context context, Runnable finished) {
        super(context);
        setEGLContextClientVersion(2);
        setRenderer(new IntroRenderer(this, finished));
        setRenderMode(GLSurfaceView.RENDERMODE_CONTINUOUSLY);
    }

    static class IntroRenderer implements Renderer {
        private final Iffs3DIntroView host;
        private final Runnable finished;
        private final float[] view=new float[16], proj=new float[16], vp=new float[16], model=new float[16], mvp=new float[16];
        private final float[] vertices={-.5f,-.5f,-.5f,.5f,-.5f,-.5f,.5f,.5f,-.5f,-.5f,.5f,-.5f,-.5f,-.5f,.5f,.5f,-.5f,.5f,.5f,.5f,.5f,-.5f,.5f,.5f};
        private final short[] order={0,1,2,0,2,3,4,6,5,4,7,6,0,4,5,0,5,1,3,2,6,3,6,7,1,5,6,1,6,2,0,3,7,0,7,4};
        private FloatBuffer vb; private ShortBuffer ib;
        private int program, pos, col, matrix; private long start=System.nanoTime(); private boolean done=false;
        IntroRenderer(Iffs3DIntroView host,Runnable finished){this.host=host;this.finished=finished;
            ByteBuffer a=ByteBuffer.allocateDirect(vertices.length*4).order(ByteOrder.nativeOrder());vb=a.asFloatBuffer();vb.put(vertices).position(0);
            ByteBuffer b=ByteBuffer.allocateDirect(order.length*2).order(ByteOrder.nativeOrder());ib=b.asShortBuffer();ib.put(order).position(0);
        }
        public void onSurfaceCreated(GL10 gl,EGLConfig cfg){
            GLES20.glClearColor(.015f,.035f,.055f,1);GLES20.glEnable(GLES20.GL_DEPTH_TEST);
            String vs="attribute vec3 a; uniform mat4 m; void main(){gl_Position=m*vec4(a,1.0);}";
            String fs="precision mediump float; uniform vec4 c; void main(){gl_FragColor=c;}";
            int v=shader(GLES20.GL_VERTEX_SHADER,vs),f=shader(GLES20.GL_FRAGMENT_SHADER,fs);
            program=GLES20.glCreateProgram();GLES20.glAttachShader(program,v);GLES20.glAttachShader(program,f);GLES20.glLinkProgram(program);
            pos=GLES20.glGetAttribLocation(program,"a");col=GLES20.glGetUniformLocation(program,"c");matrix=GLES20.glGetUniformLocation(program,"m");
        }
        private int shader(int type,String src){int s=GLES20.glCreateShader(type);GLES20.glShaderSource(s,src);GLES20.glCompileShader(s);return s;}
        public void onSurfaceChanged(GL10 gl,int w,int h){GLES20.glViewport(0,0,w,h);Matrix.perspectiveM(proj,0,58,(float)w/Math.max(1,h),.1f,100);}
        public void onDrawFrame(GL10 gl){
            GLES20.glClear(GLES20.GL_COLOR_BUFFER_BIT|GLES20.GL_DEPTH_BUFFER_BIT);
            float t=(System.nanoTime()-start)/1e9f;
            Matrix.setLookAtM(view,0,0,5.2f,11.5f,0,1,-9,0,1,0);Matrix.multiplyMM(vp,0,proj,0,view,0);
            // Three-dimensional stadium entrance tunnel and the pitch beyond it.
            box(0,-.2f,-8,18,.4f,30,.08f,.34f,.16f);
            box(-3.8f,2.7f,1,1.1f,5.5f,18,.055f,.075f,.09f);
            box(3.8f,2.7f,1,1.1f,5.5f,18,.055f,.075f,.09f);
            box(0,5.2f,1,8.7f,1,18,.045f,.06f,.075f);
            box(-7,3,-10,4,3,12,.12f,.16f,.2f);
            box(7,3,-10,4,3,12,.12f,.16f,.2f);
            // Floodlight banks and distant crowd tiers.
            for(int i=0;i<12;i++){float x=-8+i*1.45f;box(x,4.5f,-18,.18f,.18f,.18f,.9f,.95f,1);}
            for(int i=0;i<32;i++){float x=-8+i*.52f;box(x,1.25f,-14,.16f,.35f,.12f,(i%3==0)? .8f:.2f,.35f,.55f);}
            // Player walks from the tunnel toward the camera.
            float z= -1.5f + Math.min(1,t/3.8f)*4.2f;
            box(0,1.45f,z,.8f,1.25f,.42f,.88f,.9f,.86f);
            box(0,2.28f,z,.42f,.42f,.42f,.55f,.34f,.23f);
            box(-.22f,.55f,z,.22f,.75f,.24f,.06f,.1f,.18f);
            box(.22f,.55f,z,.22f,.75f,.24f,.06f,.1f,.18f);
            if(t>4.8f&&!done){done=true;host.post(finished);}
        }
        private void box(float x,float y,float z,float sx,float sy,float sz,float r,float g,float b){
            Matrix.setIdentityM(model,0);Matrix.translateM(model,0,x,y,z);Matrix.scaleM(model,0,sx,sy,sz);Matrix.multiplyMM(mvp,0,vp,0,model,0);
            GLES20.glUseProgram(program);GLES20.glUniformMatrix4fv(matrix,1,false,mvp,0);GLES20.glUniform4f(col,r,g,b,1);
            GLES20.glEnableVertexAttribArray(pos);GLES20.glVertexAttribPointer(pos,3,GLES20.GL_FLOAT,false,0,vb);
            GLES20.glDrawElements(GLES20.GL_TRIANGLES,order.length,GLES20.GL_UNSIGNED_SHORT,ib);GLES20.glDisableVertexAttribArray(pos);
        }
    }
}