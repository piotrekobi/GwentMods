// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Common/AlphaBlended_ColorGradient" {
    Properties {
        _node_332 ("node_332", 2D) = "white" {}
        _ReplaceBlackwith ("Replace Black with", Color) = (0.716,0.2890466,0,1)
        _ReplaceWhitewith ("Replace White with", Color) = (0.584,0.36,0,1)
        _MixExponent ("Mix Exponent", Float) = 1
        _UTile ("U Tile", Float) = 3
        _VTile ("V Tile", Float) = 8
        _OpacityExponent ("Opacity Exponent", Float) = 1
        _OpacityMultiplier ("Opacity Multiplier", Float) = 1
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _node_332; float4 _node_332_ST;
        float4 _ReplaceBlackwith;
        float4 _ReplaceWhitewith;
        float _MixExponent;
        float _UTile;
        float _VTile;
        float _OpacityExponent;
        float _OpacityMultiplier;
        float _Cutoff;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = tex2D(_node_332, TRANSFORM_TEX(i.uv, _node_332) * float2(_UTile, _VTile));
                float bright = pow(saturate(Luminance(c.rgb)), _MixExponent);
                float3 rgb = lerp(_ReplaceBlackwith.rgb, _ReplaceWhitewith.rgb, bright);
                return float4(rgb * i.color.rgb, saturate(pow(max(c.a, 0), _OpacityExponent) * _OpacityMultiplier) * i.color.a);
            }
            ENDCG
        }
    }
}
