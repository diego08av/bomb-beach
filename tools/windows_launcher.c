/* Single-file Windows x64 distribution. Extracts its own appended payload into
   a private temporary directory, runs embedded CPython, then removes the files.
   No downloads, elevated privileges, registry changes or adjacent assets. */
#ifndef UNICODE
#define UNICODE
#endif
#ifndef _UNICODE
#define _UNICODE
#endif
#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <wchar.h>

static void parents(wchar_t *p) {
    for (wchar_t *c=p+3;*c;c++) if (*c==L'\\'||*c==L'/') {
        wchar_t save=*c;*c=0;CreateDirectoryW(p,NULL);*c=save;
    }
}
static void clean(const wchar_t *dir) {
    wchar_t glob[32768],path[32768];WIN32_FIND_DATAW fd;
    swprintf(glob,32768,L"%ls\\*",dir);
    HANDLE h=FindFirstFileW(glob,&fd);
    if(h!=INVALID_HANDLE_VALUE) {
        do {
            if(!wcscmp(fd.cFileName,L".")||!wcscmp(fd.cFileName,L".."))continue;
            swprintf(path,32768,L"%ls\\%ls",dir,fd.cFileName);
            if(fd.dwFileAttributes&FILE_ATTRIBUTE_DIRECTORY)clean(path);
            else DeleteFileW(path);
        } while(FindNextFileW(h,&fd));FindClose(h);
    }RemoveDirectoryW(dir);
}
int WINAPI wWinMain(HINSTANCE a,HINSTANCE b,LPWSTR args,int show) {
    wchar_t exe[32768],temp[MAX_PATH],dir[MAX_PATH],path[32768],cmd[32768],python[32768],logpath[MAX_PATH];
    FILE *in=NULL,*out=NULL;uint64_t offset,size;uint32_t count,len;char magic[8],name[4096],buf[65536];int result=1;
    GetModuleFileNameW(NULL,exe,32768);
    if(_wfopen_s(&in,exe,L"rb")||!in)goto fail;
    _fseeki64(in,-16,SEEK_END);
    if(fread(&offset,8,1,in)!=1||fread(magic,1,8,in)!=8||memcmp(magic,"BBEACH01",8))goto fail;
    _fseeki64(in,offset,SEEK_SET);
    if(fread(&count,4,1,in)!=1||count>20000)goto fail;
    if(!GetTempPathW(MAX_PATH,temp)||!GetTempFileNameW(temp,L"BBeach",0,dir))goto fail;
    DeleteFileW(dir);if(!CreateDirectoryW(dir,NULL))goto fail;
    for(uint32_t i=0;i<count;i++) {
        if(fread(&len,4,1,in)!=1||len>=sizeof(name)||fread(&size,8,1,in)!=1||size>500000000)goto cleanup;
        if(fread(name,1,len,in)!=len)goto cleanup;name[len]=0;
        if(strstr(name,"..")||strchr(name,':')||name[0]=='/'||name[0]=='\\')goto cleanup;
        wchar_t rel[4096];if(!MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,name,-1,rel,4096))goto cleanup;
        swprintf(path,32768,L"%ls\\%ls",dir,rel);parents(path);
        if(_wfopen_s(&out,path,L"wb")||!out)goto cleanup;
        while(size) {
            size_t n=size>sizeof(buf)?sizeof(buf):(size_t)size;
            if(fread(buf,1,n,in)!=n||fwrite(buf,1,n,out)!=n){fclose(out);out=NULL;goto cleanup;}
            size-=n;
        }fclose(out);out=NULL;
    }
    fclose(in);in=NULL;
    swprintf(python,32768,L"%ls\\pythonw.exe",dir);
    swprintf(cmd,32768,L"\"%ls\" \"%ls\\main.py\" %ls",python,dir,args);
    swprintf(logpath,MAX_PATH,L"%lsBombBeach-launch.log",temp);
    SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};
    HANDLE log=CreateFileW(logpath,GENERIC_WRITE,FILE_SHARE_READ,&sa,CREATE_ALWAYS,FILE_ATTRIBUTE_NORMAL,NULL);
    STARTUPINFOW si={0};PROCESS_INFORMATION pi={0};si.cb=sizeof(si);
    if(log!=INVALID_HANDLE_VALUE){si.dwFlags=STARTF_USESTDHANDLES;si.hStdOutput=log;si.hStdError=log;si.hStdInput=GetStdHandle(STD_INPUT_HANDLE);}
    if(CreateProcessW(python,cmd,NULL,NULL,TRUE,0,NULL,dir,&si,&pi)) {
        WaitForSingleObject(pi.hProcess,INFINITE);DWORD exitcode=1;GetExitCodeProcess(pi.hProcess,&exitcode);
        result=(int)exitcode;CloseHandle(pi.hThread);CloseHandle(pi.hProcess);
    }
    if(log!=INVALID_HANDLE_VALUE)CloseHandle(log);
cleanup:
    if(out)fclose(out);if(in){fclose(in);in=NULL;}clean(dir);
    if(result==0)return 0;
fail:
    if(in)fclose(in);
    MessageBoxW(NULL,L"Nao foi possivel iniciar o Bomb Beach. Consulte BombBeach-launch.log na pasta temporaria do Windows.",L"Bomb Beach",MB_OK|MB_ICONERROR);
    return 1;
}
