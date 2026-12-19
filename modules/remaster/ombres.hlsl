// Moments de profondeur pour le filtre VSM. Les deux canaux restent E[z], E[z²].
// Filtrage bilatéral afin de limiter les fuites aux ruptures de profondeur.
Texture2D<float4> profondeur : register(t0);
SamplerState source : register(s0);

float4 main(float2 uv : TEXCOORD0, float2 secondaire : TEXCOORD1,
            float4 position : SV_Position) : SV_Target {
    const int2 pas[4] = {int2(-1,0),int2(1,0),int2(0,-1),int2(0,1)};
    float z = profondeur.Sample(source,uv).r;
    float2 origine = float2(z,z*z);
    float2 moments = 4*origine;
    float total = 4;
    [unroll] for (int i=0;i<4;i++) {
        float voisin = profondeur.Sample(source,uv,pas[i]).r;
        float poids = 1-smoothstep(.0008,.006,abs(voisin-z));
        moments += poids*float2(voisin,voisin*voisin);
        total += poids;
    }
    float2 moyenne = lerp(origine,moments/total,FORCE);
    return float4(moyenne.x,max(moyenne.y,moyenne.x*moyenne.x),0,0);
}
