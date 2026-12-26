// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/PremiumCards/MaskShader" {
    Properties {
        _LoopTime ("LoopTime", Float) = 1
        _MainTex ("MainTex", 2D) = "black" {}
        _Shine ("Shine", 2D) = "black" {}
        _TintColor ("TintColor", Color) = (0.5,0.5,0.5,1)
        _Speed ("Speed", Float) = 1
        [HideInInspector] _ColorMask ("ColorMask", Color) = (1,1,1,1)
        _Stencil ("Stencil ID", Float) = 0
        _StencilReadMask ("Stencil Read Mask", Float) = 255
        _StencilWriteMask ("Stencil Write Mask", Float) = 255
        _StencilComp ("Stencil Comparison", Float) = 8
        _StencilOp ("Stencil Operation", Float) = 0
        _StencilOpFail ("Stencil Fail Operation", Float) = 0
        _StencilOpZFail ("Stencil Z-Fail Operation", Float) = 0
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Stencil {
            Ref [_Stencil]
            ReadMask [_StencilReadMask]
            WriteMask [_StencilWriteMask]
            Comp [_StencilComp]
            Pass [_StencilOp]
            Fail [_StencilOpFail]
            ZFail [_StencilOpZFail]
        }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        float _LoopTime;
        sampler2D _MainTex; float4 _MainTex_ST;
        sampler2D _Shine; float4 _Shine_ST;
        float4 _TintColor;
        float _Speed;
        float4 _ColorMask;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend One One
            ZWrite Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = TEX(_MainTex, i.uv);
                float sweep = frac(_Time.y * _Speed / max(_LoopTime, 0.001)) * 2 - 1;
                float3 shine = TEX(_Shine, i.uv + float2(sweep, 0)).rgb * _TintColor.rgb;
                return float4(shine * c.rgb * c.a * i.color.a, 1) * _ColorMask;
            }
            ENDCG
        }
    }
}
