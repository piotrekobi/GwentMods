// Vertex program of the preview shaders. A shader can move its vertices first with CARD_MOVE.
CardPixel CardVertex(CardInput v) {
    CardPixel o;
#ifdef CARD_MOVE
    CARD_MOVE(v);
#endif
    o.position = UnityObjectToClipPos(v.vertex);
    o.uv = v.uv;
    o.color = v.color;
#ifdef CARD_UV2
    o.uv2 = v.uv2;
#endif
#ifdef CARD_NORMAL
    o.normal = COMPUTE_VIEW_NORMAL;
#endif
    return o;
}
