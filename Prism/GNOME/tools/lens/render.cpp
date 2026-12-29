// SPDX-License-Identifier: GPL-2.0-or-later
// Compile the actual Cogl fragment body for offline rendering. The first
// scanline is texture v=0, matching QImage and Shell (no extra flip).
#include <EGL/egl.h>
#include <GLES2/gl2.h>
#include <QImage>
#include <fstream>
#include <iterator>
#include <iostream>
#include <string>
#include <stdexcept>
#include <filesystem>
#include <cstdio>
namespace fs = std::filesystem;
static void ensure(bool condition, const char *message) {
    if (!condition) throw std::runtime_error(message);
}
static unsigned compile(GLenum kind, const std::string &code) {
    auto shader=glCreateShader(kind);
    const char *src=code.c_str();
    glShaderSource(shader,1,&src,nullptr);
    glCompileShader(shader);
    GLint ok=0;
    glGetShaderiv(shader,GL_COMPILE_STATUS,&ok);
    if(!ok) {
        char log[4096]={};
        glGetShaderInfoLog(shader,sizeof(log),nullptr,log);
        throw std::runtime_error(log);
    }
    return shader;
}
int main(int argc,char **argv) try {
    ensure(argc==3,"usage: render path-to-ignition-extension output-directory");
    fs::path src(argv[1]), dest(argv[2]);
    fs::create_directories(dest);
    constexpr auto width=1440,height=900;
    EGLDisplay display=eglGetDisplay(EGL_DEFAULT_DISPLAY);
    ensure(eglInitialize(display,nullptr,nullptr),"EGL initialization failed. Try EGL_PLATFORM=surfaceless");
    EGLint spec[]={EGL_RED_SIZE,8,EGL_GREEN_SIZE,8,EGL_BLUE_SIZE,8,EGL_ALPHA_SIZE,8,
        EGL_SURFACE_TYPE,EGL_PBUFFER_BIT,EGL_RENDERABLE_TYPE,EGL_OPENGL_ES2_BIT,EGL_NONE};
    EGLConfig conf;
    EGLint n;
    ensure(eglChooseConfig(display,spec,&conf,1,&n)&&n==1,"no GLES2 pbuffer");
    EGLint pbuf[]={EGL_WIDTH,width,EGL_HEIGHT,height,EGL_NONE};
    auto surface=eglCreatePbufferSurface(display,conf,pbuf);
    EGLint ver[]={EGL_CONTEXT_CLIENT_VERSION,2,EGL_NONE};
    auto ctx=eglCreateContext(display,conf,EGL_NO_CONTEXT,ver);
    ensure(eglMakeCurrent(display,surface,surface,ctx),"context unavailable");
    std::cout << glGetString(GL_RENDERER) << "\n";
    auto vs=compile(GL_VERTEX_SHADER,
        "attribute vec2 vertex;varying highp vec2 st;void main(){st=.5+.5*vertex;gl_Position=vec4(vertex,0.,1.);}");
    std::ifstream input(src/"glass.glsl");
    std::string code((std::istreambuf_iterator<char>(input)),{});
    auto at=code.find("// fragment\n");
    ensure(at!=std::string::npos,"fragment delimiter missing");
    code.replace(at,12,"void main(){vec4 cogl_tex_coord_in[1];cogl_tex_coord_in[0]=vec4(st,0.,1.);"
        "vec4 cogl_color_out=texture2D(cogl_sampler0,st);\n");
    auto frag=compile(GL_FRAGMENT_SHADER,
        "precision highp float; varying highp vec2 st;uniform sampler2D cogl_sampler0;\n"+
        code+"\n gl_FragColor=cogl_color_out;}\n");
    auto prog=glCreateProgram();
    glAttachShader(prog,vs);
    glAttachShader(prog,frag);
    glBindAttribLocation(prog,0,"vertex");
    glLinkProgram(prog);
    GLint linked;
    glGetProgramiv(prog,GL_LINK_STATUS,&linked);
    ensure(linked,"shader link failed");
    glUseProgram(prog);
    GLuint tex;
    glGenTextures(1,&tex);
    glBindTexture(GL_TEXTURE_2D,tex);
    for (auto p:{GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D,p,GL_CLAMP_TO_EDGE);
    for (auto p:{GL_TEXTURE_MIN_FILTER,GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D,p,GL_LINEAR);
    // RGBA makes an odd-width plate safe for four-byte unpack alignment.
    auto img=QImage((src/"Glass.png").c_str()).convertToFormat(QImage::Format_RGBA8888);
    ensure(!img.isNull() && img.bytesPerLine()==img.width()*4,"missing or invalid Glass.png");
    glPixelStorei(GL_UNPACK_ALIGNMENT,4);
    glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,img.width(),img.height(),0,GL_RGBA,GL_UNSIGNED_BYTE,img.constBits());
    glUniform1i(glGetUniformLocation(prog,"cogl_sampler0"),0);
    for (auto name:{"startup","power","rain"}) {
        auto loc=glGetUniformLocation(prog,name);
        ensure(loc>=0,"uniform missing");
        glUniform1f(loc,1);
    }
    auto loc=glGetUniformLocation(prog,"seconds");
    ensure(loc>=0,"seconds missing");
    GLfloat corners[]={-1,-1,1,-1,-1,1,1,1};
    glVertexAttribPointer(0,2,GL_FLOAT,GL_FALSE,0,corners);
    glEnableVertexAttribArray(0);
    glViewport(0,0,width,height);
    QImage frame(width,height,QImage::Format_RGBA8888);
    for (int i=0;i<24;++i) {
        glUniform1f(loc,static_cast<float>(i));
        glDrawArrays(GL_TRIANGLE_STRIP,0,4);
        glReadPixels(0,0,width,height,GL_RGBA,GL_UNSIGNED_BYTE,frame.bits());
        ensure(glGetError()==GL_NO_ERROR,"GL render failed");
        char name[30];
        std::snprintf(name,sizeof name,"lens-%02d.jpg",i);
        ensure(frame.save((dest/name).c_str(),"JPG",95),"failed to write frame");
    }
    glDeleteTextures(1,&tex);
    glDeleteShader(frag); glDeleteShader(vs); glDeleteProgram(prog);
    eglMakeCurrent(display,EGL_NO_SURFACE,EGL_NO_SURFACE,EGL_NO_CONTEXT);
    eglDestroySurface(display,surface); eglDestroyContext(display,ctx); eglTerminate(display);
    std::cout<<"24 frames at 1440 x 900\n";
    return 0;
} catch (const std::exception &e) {
    std::cerr<<e.what()<<"\n";
    return 1;
}
