// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "Custom/Cards/CardCore/ImageLayerShaderDissolve" {
    Properties {
        _DissolveMask ("DissolveMask", 2D) = "white" {}
        _MainTex ("MainTex", 2D) = "white" {}
        _DissolveColorRamp ("DissolveColorRamp", 2D) = "white" {}
        _ColorGRadInfluence ("ColorGRadInfluence", Range(0, 10)) = 1
        _BlackBurnInfluence ("BlackBurnInfluence", Float) = 0
        _Progress ("Progress", Range(0, 1)) = 0
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="AlphaTest" "RenderType"="TransparentCutout" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../CardPreview.cginc"
        sampler2D _DissolveMask; float4 _DissolveMask_ST;
        sampler2D _MainTex; float4 _MainTex_ST;
        sampler2D _DissolveColorRamp; float4 _DissolveColorRamp_ST;
        float _ColorGRadInfluence;
        float _BlackBurnInfluence;
        float _Progress;
        float _Cutoff;
        #include "../CardVertex.cginc"
        ENDCG
        Pass {
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = TEX(_MainTex, i.uv);
                float left = TEX(_DissolveMask, i.uv).r - _Progress;
                clip(min(left, c.a - 0.5));
                float edge = saturate(1 - left * 5) * step(0.001, _Progress);
                c.rgb *= 1 - saturate(edge * _BlackBurnInfluence);
                c.rgb += tex2D(_DissolveColorRamp, float2(1 - edge, 0.5)).rgb * edge * _ColorGRadInfluence;
                return float4(c.rgb, 1);
            }
            ENDCG
        }
    }
}
