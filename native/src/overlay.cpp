// Panneau en jeu (Dear ImGui sur Direct3D 11) : s'ouvre avec F10 (réglable dans jeu.ini), dans le salon
// d'escarmouche comme en partie. Choix de la couleur de chaque joueur, à la manière de Command & Conquer.
#include <d3d11.h>
#include <dxgi.h>

#include "corp.h"
#include "MinHook.h"
#include "imgui.h"
#include "imgui_impl_dx11.h"
#include "imgui_impl_win32.h"

extern IMGUI_IMPL_API LRESULT ImGui_ImplWin32_WndProcHandler(HWND, UINT, WPARAM, LPARAM);

namespace {
using Present = HRESULT(STDMETHODCALLTYPE *)(IDXGISwapChain *, UINT, UINT);
Present g_present = nullptr;
HWND g_hwnd = nullptr;
WNDPROC g_wndproc = nullptr;
ID3D11Device *g_dev = nullptr;
ID3D11DeviceContext *g_ctx = nullptr;
bool g_pret = false, g_visible = false, g_touche_avant = false;
ULONGLONG g_debut = 0;
int g_touche = VK_F10;

struct Teinte { const char *nom; uint8_t r, g, b; };
// Palette à la Command & Conquer : couleurs franches, bien distinctes sur la carte.
const Teinte kTeintes[] = {
    {"Bleu", 0, 90, 255},      {"Rouge", 220, 20, 20},     {"Vert", 30, 170, 40},      {"Jaune", 240, 220, 0},
    {"Orange", 255, 128, 0},   {"Violet", 140, 60, 220},   {"Cyan", 0, 210, 230},      {"Rose", 255, 105, 180},
    {"Blanc", 240, 240, 240},  {"Gris", 128, 128, 128},    {"Noir", 35, 35, 35},       {"Marron", 120, 70, 30},
    {"Turquoise", 0, 150, 140}, {"Or", 210, 170, 40},      {"Kaki", 110, 120, 60},     {"Bordeaux", 120, 10, 40},
};

LRESULT CALLBACK wndproc(HWND h, UINT msg, WPARAM w, LPARAM l) {
    if (g_visible && g_pret) {
        ImGui_ImplWin32_WndProcHandler(h, msg, w, l);
        bool entree = (msg >= WM_MOUSEFIRST && msg <= WM_MOUSELAST) || (msg >= WM_KEYFIRST && msg <= WM_KEYLAST) ||
                      msg == WM_INPUT || msg == WM_SETCURSOR;
        if (entree) return msg == WM_SETCURSOR ? TRUE : 0;  // le jeu ne reçoit pas les clics destinés au panneau
    }
    return CallWindowProcW(g_wndproc, h, msg, w, l);
}

bool init_imgui(IDXGISwapChain *sc) {
    DXGI_SWAP_CHAIN_DESC d;
    if (FAILED(sc->GetDesc(&d)) || FAILED(sc->GetDevice(__uuidof(ID3D11Device), reinterpret_cast<void **>(&g_dev))))
        return false;
    g_dev->GetImmediateContext(&g_ctx);
    g_hwnd = d.OutputWindow;
    ImGui::CreateContext();
    ImGuiIO &io = ImGui::GetIO();
    io.IniFilename = nullptr;
    io.ConfigFlags |= ImGuiConfigFlags_NoMouseCursorChange;
    // Police avec accents (Latin-1) ; à défaut, la police intégrée.
    if (!io.Fonts->AddFontFromFileTTF("C:\\Windows\\Fonts\\segoeui.ttf", 19.0f, nullptr, io.Fonts->GetGlyphRangesDefault()))
        io.Fonts->AddFontDefault();
    ImGui::StyleColorsDark();
    ImGuiStyle &st = ImGui::GetStyle();
    st.WindowRounding = 4;
    st.FrameRounding = 3;
    st.Colors[ImGuiCol_WindowBg] = ImVec4(0.06f, 0.08f, 0.10f, 0.94f);
    st.Colors[ImGuiCol_TitleBgActive] = ImVec4(0.10f, 0.30f, 0.20f, 1.0f);
    ImGui_ImplWin32_Init(g_hwnd);
    ImGui_ImplDX11_Init(g_dev, g_ctx);
    g_wndproc = reinterpret_cast<WNDPROC>(SetWindowLongPtrW(g_hwnd, GWLP_WNDPROC, reinterpret_cast<LONG_PTR>(wndproc)));
    g_debut = GetTickCount64();
    corp_log("panneau attaché à la fenêtre du jeu");
    return true;
}

ImVec4 vec(uint8_t r, uint8_t g, uint8_t b) { return ImVec4(r / 255.f, g / 255.f, b / 255.f, 1.f); }

const char *nom_civ(int civ) { return civ == 1 ? "UNSC" : civ == 2 ? "Covenant" : "?"; }

void panneau() {
    ImGui::SetNextWindowSize(ImVec2(640, 0), ImGuiCond_FirstUseEver);
    ImGui::SetNextWindowPos(ImVec2(60, 60), ImGuiCond_FirstUseEver);
    bool ouvert = true;
    ImGui::Begin("HALO WARS CORP — Couleurs des armées", &ouvert, ImGuiWindowFlags_NoCollapse | ImGuiWindowFlags_AlwaysAutoResize);
    ImGui::TextWrapped("Choisis la couleur de chaque joueur avant de lancer l'escarmouche. Ordre des joueurs : "
                       "celui des emplacements du salon (équipe 1 de haut en bas, puis équipe 2).");
    ImGui::TextDisabled("État : %s. Sans effet si « Couleurs ami/ennemi » est activé dans les options.", game_etat());
    ImGui::Separator();

    InfoJoueur partie[kMaxJoueurs + 1];
    int np = joueurs_partie(partie, kMaxJoueurs + 1);
    for (int j = 1; j <= kMaxJoueurs; ++j) {
        ImGui::PushID(j);
        Couleur c = couleur_joueur(j);
        ImGui::AlignTextToFramePadding();
        ImGui::Text("Joueur %d", j);
        for (int i = 0; i < np; ++i)
            if (partie[i].id == j) {
                ImGui::SameLine();
                ImGui::TextDisabled("(%s, équipe %d)", nom_civ(partie[i].civ), partie[i].equipe);
            }
        ImGui::SameLine(190);
        if (ImGui::Button(c.active ? "Origine" : "[Origine]")) definir_couleur(j, Couleur{});
        for (const Teinte &t : kTeintes) {
            ImGui::SameLine();
            bool choisie = c.active && c.r == t.r && c.g == t.g && c.b == t.b;
            if (choisie) ImGui::PushStyleVar(ImGuiStyleVar_FrameBorderSize, 3.f);
            if (ImGui::ColorButton(t.nom, vec(t.r, t.g, t.b), ImGuiColorEditFlags_NoTooltip | ImGuiColorEditFlags_NoBorder * !choisie,
                                   ImVec2(20, 20)))
                definir_couleur(j, Couleur{true, t.r, t.g, t.b});
            if (choisie) ImGui::PopStyleVar();
            if (ImGui::IsItemHovered()) ImGui::SetTooltip("%s", t.nom);
        }
        ImGui::SameLine();
        float f[3] = {c.r / 255.f, c.g / 255.f, c.b / 255.f};
        if (ImGui::ColorEdit3("##perso", f, ImGuiColorEditFlags_NoInputs | ImGuiColorEditFlags_NoLabel))
            definir_couleur(j, Couleur{true, uint8_t(f[0] * 255), uint8_t(f[1] * 255), uint8_t(f[2] * 255)});
        if (ImGui::IsItemHovered()) ImGui::SetTooltip("Couleur personnalisée");
        ImGui::PopID();
    }
    ImGui::Separator();
    if (ImGui::Button("Tout remettre d'origine"))
        for (int j = 1; j <= kMaxJoueurs; ++j) definir_couleur(j, Couleur{});
    ImGui::SameLine();
    ImGui::TextDisabled("Enregistré automatiquement. Touche du panneau : F10.");
    ImGui::End();
    if (!ouvert) g_visible = false;
}

HRESULT STDMETHODCALLTYPE present(IDXGISwapChain *sc, UINT sync, UINT flags) {
    if (!g_pret) g_pret = init_imgui(sc);
    if (g_pret) {
        bool appuyee = (GetAsyncKeyState(g_touche) & 0x8000) != 0;
        if (appuyee && !g_touche_avant && GetForegroundWindow() == g_hwnd) g_visible = !g_visible;
        g_touche_avant = appuyee;
        bool annonce = GetTickCount64() - g_debut < 12000;
        if (g_visible || annonce) {
            ImGui_ImplDX11_NewFrame();
            ImGui_ImplWin32_NewFrame();
            ImGui::GetIO().MouseDrawCursor = g_visible;
            ImGui::NewFrame();
            if (g_visible) panneau();
            else {
                ImGui::SetNextWindowPos(ImVec2(20, 20));
                ImGui::SetNextWindowBgAlpha(0.7f);
                ImGui::Begin("##annonce", nullptr, ImGuiWindowFlags_NoDecoration | ImGuiWindowFlags_NoInputs |
                                                     ImGuiWindowFlags_AlwaysAutoResize | ImGuiWindowFlags_NoNav);
                ImGui::Text("HALO WARS CORP — F10 : couleurs des armées");
                ImGui::End();
            }
            ImGui::Render();
            ID3D11Texture2D *bb = nullptr;
            if (SUCCEEDED(sc->GetBuffer(0, __uuidof(ID3D11Texture2D), reinterpret_cast<void **>(&bb)))) {
                ID3D11RenderTargetView *rtv = nullptr;
                if (SUCCEEDED(g_dev->CreateRenderTargetView(bb, nullptr, &rtv))) {
                    g_ctx->OMSetRenderTargets(1, &rtv, nullptr);
                    ImGui_ImplDX11_RenderDrawData(ImGui::GetDrawData());
                    rtv->Release();
                }
                bb->Release();
            }
        }
    }
    return g_present(sc, sync, flags);
}
}  // namespace

bool overlay_init() {
    g_touche = config_touche();
    // Table virtuelle de IDXGISwapChain via une chaîne d'échange factice sur une fenêtre cachée.
    WNDCLASSEXW wc{sizeof wc, 0, DefWindowProcW, 0, 0, GetModuleHandleW(nullptr), nullptr, nullptr, nullptr, nullptr,
                   L"corp_factice", nullptr};
    RegisterClassExW(&wc);
    HWND h = CreateWindowW(L"corp_factice", L"", WS_OVERLAPPEDWINDOW, 0, 0, 64, 64, nullptr, nullptr, wc.hInstance, nullptr);
    DXGI_SWAP_CHAIN_DESC d{};
    d.BufferCount = 1;
    d.BufferDesc.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
    d.BufferUsage = DXGI_USAGE_RENDER_TARGET_OUTPUT;
    d.OutputWindow = h;
    d.SampleDesc.Count = 1;
    d.Windowed = TRUE;
    IDXGISwapChain *sc = nullptr;
    ID3D11Device *dev = nullptr;
    ID3D11DeviceContext *ctx = nullptr;
    HRESULT hr = D3D11CreateDeviceAndSwapChain(nullptr, D3D_DRIVER_TYPE_HARDWARE, nullptr, 0, nullptr, 0, D3D11_SDK_VERSION,
                                               &d, &sc, &dev, nullptr, &ctx);
    bool ok = false;
    if (SUCCEEDED(hr)) {
        void *cible = (*reinterpret_cast<void ***>(sc))[8];  // IDXGISwapChain::Present
        MH_Initialize();  // déjà fait par game.cpp le cas échéant (MH_ERROR_ALREADY_INITIALIZED)
        ok = MH_CreateHook(cible, reinterpret_cast<void *>(&present), reinterpret_cast<void **>(&g_present)) == MH_OK &&
             MH_EnableHook(cible) == MH_OK;
        sc->Release();
        dev->Release();
        ctx->Release();
    } else {
        corp_log("création du périphérique factice impossible (0x%08lX)", hr);
    }
    DestroyWindow(h);
    UnregisterClassW(L"corp_factice", wc.hInstance);
    return ok;
}
