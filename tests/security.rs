#[test]
fn ammonia_filters_urls_set_by_svg_animation_elements() {
    // mdo's production policy rejects SVG entirely. Configure a test-only
    // builder that permits the vulnerable elements so this regression test
    // exercises RUSTSEC-2026-0213 rather than relying on that broader policy.
    let payload = r#"
        <svg>
            <a>
                <set attributeName="href" to="javascript:alert('SET_XSS')"></set>
                <set attributeName="href" to="https://example.com/set"></set>
                <animate attributeName="href" values="javascript:alert('ANIMATE_XSS')"></animate>
                <animate attributeName="href" values="https://example.com/animate"></animate>
            </a>
        </svg>
    "#;

    let sanitized = ammonia::Builder::default()
        .add_tags(&["svg", "a", "set", "animate"])
        .add_tag_attributes("set", &["attributeName", "to"])
        .add_tag_attributes("animate", &["attributeName", "values"])
        .clean(payload)
        .to_string();

    assert!(!sanitized.contains("javascript:"), "{sanitized}");
    assert!(!sanitized.contains("SET_XSS"), "{sanitized}");
    assert!(!sanitized.contains("ANIMATE_XSS"), "{sanitized}");
    assert!(sanitized.contains("https://example.com/set"), "{sanitized}");
    assert!(
        sanitized.contains("https://example.com/animate"),
        "{sanitized}"
    );
}

#[test]
fn ammonia_filters_href_on_mathml_set_tag() {
    // mdo's production policy rejects MathML and SVG entirely. Configure a
    // test-only builder that permits `math`, `mi`, `set`, and `set[href]` so
    // this regression test exercises RUSTSEC-2026-0716 directly.
    let payload = r#"
        <math xmlns="http://www.w3.org/1998/Math/MathML">
            <set href="javascript:alert('MATH_SET_XSS')"><mi>x</mi></set>
            <set href="https://example.com/math-set"><mi>ok</mi></set>
        </math>
    "#;

    let sanitized = ammonia::Builder::default()
        .add_tags(&["math", "mi", "set"])
        .add_tag_attributes("set", &["href"])
        .clean(payload)
        .to_string();

    assert!(!sanitized.contains("javascript:"), "{sanitized}");
    assert!(!sanitized.contains("MATH_SET_XSS"), "{sanitized}");
    assert!(
        sanitized.contains("https://example.com/math-set"),
        "{sanitized}"
    );
}
