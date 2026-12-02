// Common helpers shared by the outline shaders.
// Cutout handling + screen space sampling helpers.

#ifndef EPO_MISK_CG_INCLUDED
#define EPO_MISK_CG_INCLUDED

sampler2D _CutoutTexture;
float4 _CutoutTexture_ST;
float4 _CutoutMask;
float _CutoutThreshold;
float _TextureIndex;

// Declared by the shaders themselves when needed.
#define DefineCoords
#define PostprocessCoords
#define FixDepth
#define DEFINE_CUTOUT

#if defined(USE_CUTOUT)
    #define TRANSFORM_CUTOUT o.uv = TRANSFORM_TEX(v.uv, _CutoutTexture);
#else
    #define TRANSFORM_CUTOUT
#endif

#if defined(USE_CUTOUT)
    #define CHECK_CUTOUT { float4 epoCutoutSample = tex2D(_CutoutTexture, i.uv); if (dot(epoCutoutSample, _CutoutMask) < _CutoutThreshold) discard; }
#else
    #define CHECK_CUTOUT
#endif

// (texture, screen position, texture scale/offset) -> value under the pixel.
#define FetchTexelAtFrom(tex, screenPos, st) tex2D(tex, (screenPos.xy / max(screenPos.w, 0.0001)))

inline float GetScaler(float4 screenPos, half4 texel)
{
    return saturate(texel.a);
}

#endif
