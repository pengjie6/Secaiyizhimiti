// Expands the silhouette stored in the temporary buffer.
// The C# side calls this shader twice per iteration (horizontal shift, then vertical shift).

Shader "Hidden/EPO/Dilate"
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
                Comp Always
                Pass Keep
                Fail Keep
                ZFail Keep
            }

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile __ BASE_QALITY_DILATE HIGH_QUALITY_DILATE ULTRA_QUALITY_DILATE
            #pragma multi_compile __ USE_INFO_BUFFER
            #pragma fragmentoption ARB_precision_hint_fastest

            #include "UnityCG.cginc"

            sampler2D _MainTex;
            float4 _EPOTexelSize;
            float4 _Shift;
            float _EffectSize;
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

                float2 offset = _Shift.xy * _EPOTexelSize.xy;
                float2 perpendicular = float2(offset.y, offset.x);

                half4 result = tex2D(_MainTex, uv);
                result = max(result, tex2D(_MainTex, uv + offset));
                result = max(result, tex2D(_MainTex, uv - offset));
                result = max(result, tex2D(_MainTex, uv + perpendicular));
                result = max(result, tex2D(_MainTex, uv - perpendicular));

                return result;
            }
            ENDCG
        }
    }
}
