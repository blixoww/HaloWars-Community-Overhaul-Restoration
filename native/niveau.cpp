// Lecteur MCC uniquement. Interroger le crête-mètre de la session du jeu, sans capturer de son.
#define NOMINMAX
#include <windows.h>
#include <mmdeviceapi.h>
#include <audiopolicy.h>
#include <endpointvolume.h>
#include <wrl/client.h>
#include <cwchar>
#include <algorithm>

using Microsoft::WRL::ComPtr;

// Les en-têtes llvm-mingw utilisés par le projet ne fournissent que la déclaration anticipée.
#ifndef __IAudioMeterInformation_INTERFACE_DEFINED__
struct IAudioMeterInformation : IUnknown {
    virtual HRESULT STDMETHODCALLTYPE GetPeakValue(float*) = 0;
    virtual HRESULT STDMETHODCALLTYPE GetMeteringChannelCount(UINT*) = 0;
    virtual HRESULT STDMETHODCALLTYPE GetChannelsPeakValues(UINT, float*) = 0;
    virtual HRESULT STDMETHODCALLTYPE QueryHardwareSupport(DWORD*) = 0;
};
__CRT_UUID_DECL(IAudioMeterInformation, 0xc02216f6,0x8c67,0x4b5b,0x9d,0x00,0xd0,0x08,0xe7,0x3e,0x00,0x64)
#endif

static bool estJeu(DWORD pid) {
    HANDLE process = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, FALSE, pid);
    if (!process) return false;
    wchar_t path[4096];
    DWORD taille = ARRAYSIZE(path);
    bool ok = QueryFullProcessImageNameW(process, 0, path, &taille);
    CloseHandle(process);
    if (!ok) return false;
    const auto nom = wcsrchr(path, L'\\');
    return nom && !_wcsicmp(nom + 1, L"xgameFinal.exe");
}

static float lire() {
    ComPtr<IMMDeviceEnumerator> devices;
    ComPtr<IMMDevice> device;
    ComPtr<IAudioSessionManager2> manager;
    ComPtr<IAudioSessionEnumerator> sessions;
    int count = 0;
    if (FAILED(CoCreateInstance(__uuidof(MMDeviceEnumerator), nullptr, CLSCTX_ALL, IID_PPV_ARGS(&devices))) ||
        FAILED(devices->GetDefaultAudioEndpoint(eRender, eMultimedia, &device)) ||
        FAILED(device->Activate(__uuidof(IAudioSessionManager2), CLSCTX_ALL, nullptr,
                                reinterpret_cast<void**>(manager.GetAddressOf()))) ||
        FAILED(manager->GetSessionEnumerator(&sessions)) || FAILED(sessions->GetCount(&count)))
        return -2.f;
    float niveau = -1.f;
    for (int i = 0; i < count; ++i) {
        ComPtr<IAudioSessionControl> control;
        ComPtr<IAudioSessionControl2> session;
        ComPtr<IAudioMeterInformation> meter;
        AudioSessionState etat;
        DWORD pid;
        float peak;
        if (SUCCEEDED(sessions->GetSession(i, &control)) && SUCCEEDED(control->GetState(&etat)) &&
            etat == AudioSessionStateActive && SUCCEEDED(control.As(&session)) &&
            SUCCEEDED(session->GetProcessId(&pid)) && pid && estJeu(pid) &&
            SUCCEEDED(control.As(&meter)) && SUCCEEDED(meter->GetPeakValue(&peak)))
            niveau = std::max(niveau, peak);
    }
    return niveau;
}

extern "C" __declspec(dllexport) float niveau_jeu() {
    HRESULT init = CoInitializeEx(nullptr, COINIT_MULTITHREADED);
    if (FAILED(init) && init != RPC_E_CHANGED_MODE) return -2.f;
    float niveau = lire();
    if (SUCCEEDED(init)) CoUninitialize();
    return niveau;
}
