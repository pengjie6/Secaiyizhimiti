// Copies the screen space render target inside the screen space bounds of every outlinable.
// The stencil ref of the destination is replaced, wich marks the silhouette of the objects
// and lets the final blit avoid drawing the outline over the object itself.

Shader "Hidden/EPO/BasicBlit"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
    }

    SubShader
    {
        Cull Off
        ZWrite Off
        ZTest Always
        Blend One Zero

        Pass
        {
            Stencil
            {
                Ref [_OutlineRef]
                ReadMask 255
                WriteMask 255
                Comp Always
                Pass Replace
                Fail Keep
                ZFail Keep
            }

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile __ EDGE_MASK
            #pragma multi_compile __ USE_INFO_BUFFER
            #pragma fragmentoption ARB_precision_hint_fastest

            #include "UnityCG.cginc"

            sampler2D _MainTex;
            float4 _EPOTexelSize;
            float2 _Scale;

            struct appdata
            {
                float4 vertex : POSITION;
                float3 normal : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                float4 vertex : SV_POSITION;
                float4 screenUV : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            v2f vert (appdata v)
            {
                v2f o;

                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);

                o.vertex = UnityObjectToClipPos(v.vertex);
                o.screenUV = ComputeScreenPos(o.vertex);

                return o;
            }

            half4 frag (v2f i) : SV_Target
            {
                float2 uv = i.screenUV.xy / max(i.screenUV.w, 0.0001);

                #if UNITY_UV_STARTS_AT_TOP
                    if (_EPOTexelSize.y < 0)
                        uv.y = 1.0 - uv.y;
                #endif

                half4 color = tex2D(_MainTex, uv);

                if (color.a <= 0.002)
                    discard;

                return color;
            }
            ENDCG
        }
    }
}
