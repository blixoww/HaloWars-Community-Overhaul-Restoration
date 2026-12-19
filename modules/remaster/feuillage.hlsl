// CORP | Feuillage PC, profils VS 5.0. Les passes partagent la même déformation.
// PASS 0 = éclairage par sommet, 2 = normales par pixel, 6 = ombres.
// Le conteneur FXB fournit déjà les tampons et la table de liaison des ressources.
cbuffer cbShared : register(b0) {
    float4 projection[4] : packoffset(c0);
    float4 soleil[4] : packoffset(c5);
    float4 decalage : packoffset(c9);
    float4 cascades : packoffset(c10);
    float4 profondeur[8] : packoffset(c11);
    float3 oeil : packoffset(c19);
    float3 versSoleil : packoffset(c20);
    float4 direct : packoffset(c21);
    bool brumeBasse : packoffset(c22);
    float4 brouillard : packoffset(c24);
    float4 ciel[7] : packoffset(c25);
};
cbuffer Terrain : register(b4) {
    float4 grille : packoffset(c4);
    float3 origine : packoffset(c11);
    float3 etendue : packoffset(c12);
    bool jour : packoffset(c34.x);
    bool local : packoffset(c34.y);
    int nbLumieres : packoffset(c34.w);
    float gAnimTime : packoffset(c36.z);
    float gNumVertsPerBlade : packoffset(c37.x);
};
struct Brin { float3 pos; float3 normale; float2 uv; };
SamplerState sol : register(s1);
#if PASS == 0
struct Lampe {
    float4 position, couleur, attenuation, axe;
    float4 colonnes[3];
    float2 fin;
};
Texture2DArray<float4> ombres : register(t0);
StructuredBuffer<Lampe> lampes : register(t1);
Texture2D<float4> terrain : register(t2);
StructuredBuffer<Brin> brins : register(t3);
SamplerState ponctuel : register(s2);
#else
Texture2D<float4> terrain : register(t0);
StructuredBuffer<Brin> brins : register(t1);
#endif

struct Sortie {
    float4 clipPos : SV_Position;
    float4 couche : TEXCOORD0;
#if PASS != 6
    float4 monde : TEXCOORD3;
#if PASS == 0
    float4 lumiere : TEXCOORD1;
#else
    float3 normale : TEXCOORD1;
#endif
#endif
};

float2 brume(float3 p, float3 vue, float distanceVue) {
    float d = max(0, dot(vue,vue)-brouillard.y);
    float part = 0;
    if (brumeBasse) {
        float dy = vue.y;
        float coupe = saturate((brouillard.w-p.y)/(abs(dy)<0.0001 ? 0.0001 : dy));
        part = distanceVue * (dy>=0 ? coupe : 1-coupe);
    }
    return saturate(exp2(-float2(d,part*part)*brouillard.xz));
}

#if PASS == 0
float ombrage(float4 p) {
    float3 q = float3(dot(p,soleil[0]),dot(p,soleil[1]),dot(p,soleil[2]));
    float rayon = floor(max(abs(q.x),abs(q.y))*cascades.w);
    float niveau = clamp(floor(log2(max(.5,rayon)))+1,0,min(7,cascades.x));
    q.xy *= max(1,exp2(cascades.x-niveau));
    if (niveau>=cascades.x && max(abs(q.x),abs(q.y))>.999) return 1;
    float2 uv = q.xy*float2(.5,-.5)+decalage.y;
    float z = saturate(dot(float2(q.z,1),profondeur[(uint)niveau].xy));
    float masque = ombres.SampleLevel(ponctuel,float3(uv,niveau),0).x;
    float ombre = smoothstep(.0001,.001,z-masque);
#if PENOMBRE
    // Comparer avant de moyenner. Ne jamais mélanger deux cascades.
    const int2 pas[4] = {int2(-1,0),int2(1,0),int2(0,-1),int2(0,1)};
    float cumul = 0;
    [unroll] for (int i=0;i<4;i++) {
        float voisin = ombres.SampleLevel(ponctuel,float3(uv,niveau),0,pas[i]).x;
        cumul += smoothstep(.0001,.001,z-voisin);
    }
    ombre = lerp(ombre,cumul*.25,.55*FORCE);
#endif
    return lerp(1, direct.w, ombre);
}

float3 eclairer(float4 p, float3 n, float3 vue) {
    if (dot(n,vue)<0) n = -n;
    float4 a = float4(n,1), b = n.yzzx*n.xyzz;
    float3 amb = float3(dot(ciel[0],a),dot(ciel[1],a),dot(ciel[2],a))
               + float3(dot(ciel[3],b),dot(ciel[4],b),dot(ciel[5],b))
               + ciel[6].xyz*(n.x*n.x-n.y*n.y);
    // Diffusion douce à contre-jour et bord chaud sur les feuilles rasantes.
    float incidence = dot(n,versSoleil);
    float3 flux = direct.rgb * (saturate(incidence) +
                  FORCE * saturate(-incidence)*float3(.085,.135,.045));
    if (local) {
        [loop] for (int i=0;i<nbLumieres;i++) {
            Lampe l = lampes[i];
            float3 delta = l.position.xyz-p.xyz;
            float d = max(length(delta),.001);
            float3 dir = delta/d;
            float3 poids = saturate(float3(dot(n,dir),
                l.attenuation.z-dot(l.axe.xyz,dir)*l.attenuation.y,
                d*l.position.w+l.couleur.w));
            poids *= poids*(3-2*poids);
            flux += l.couleur.rgb*poids.x*poids.y*poids.z*saturate(l.attenuation.x/d);
        }
    }
    return max(0,amb) + (jour ? saturate(flux) : float3(1,1,1))*ombrage(p);
}
#endif

Sortie main(uint id : SV_VertexID) {
    uint index = id & 65535u;
    uint touffe = index / 10u;
    Brin brin = brins[(id>>16)*(uint)gNumVertsPerBlade + index%10u];
    float r = 1+257*frac(touffe*.00123855983838439);
    float graine = frac(r*r);
    float2 cellule = float2(touffe>>6,touffe&63u)+grille.zw;
    cellule.x += .5;
    cellule += (graine*2-1)*.9;
    float3 ancre = terrain.SampleLevel(sol,cellule.yx*grille.x,0).zyx*etendue-origine;
    ancre.xz += cellule*grille.y;
    float s,c;
    sincos(360*graine,s,c);
    float2x2 rotation = float2x2(c,s,-s,c);
    float3 tige = brin.pos;
    tige.xz = mul(rotation,tige.xz);
    tige.y *= max(.25,graine);
    float3 n = brin.normale;
    n.xz = mul(rotation,n.xz);

    // Les deux fronts d'air avancent à des vitesses différentes. Les racines
    // restent fixes et l'inclinaison des normales suit la courbure des tiges.
    float phase = dot(ancre.xz,float2(.058,.032));
    float vague = sin(phase+gAnimTime*1.63);
    float souffle = sin(phase*2.7-gAnimTime*2.41+graine*2.2);
    float2 vent = FORCE*float2(.102*vague+.037*souffle,.048*vague-.029*souffle);
    float hauteur = max(tige.y,0);
    float souplesse = hauteur/(hauteur+1.6);
    tige.xz += vent*hauteur*souplesse;
    n.y -= dot(n.xz,vent)*souplesse*(2-souplesse);
    n = normalize(n);
    float4 p = float4(ancre+tige,1);
    float3 vue = oeil-p.xyz;
    float d = length(vue);
    float fondu = saturate((500-d)*.01);
    Sortie o;
    o.clipPos = float4(dot(p,projection[0]),dot(p,projection[1]),
                       dot(p,projection[2]),dot(p,projection[3]));
#if PASS == 6
    o.couche = float4(brin.uv,o.clipPos.z,fondu);
#else
    o.couche = float4(brin.uv,brume(p.xyz,vue,d));
    o.monde = p;
#if PASS == 0
    o.lumiere = float4(eclairer(p,n,vue),fondu);
#else
    o.normale = n;
#endif
#endif
    return o;
}
