from tools.powerpoint import PowerPointAnalyzer, PowerPointWriter, SlideContent, BlockContent

# Analyze template
analyzer = PowerPointAnalyzer()
analysis = analyzer.analyze_template("src/tools/powerpoint/my_template.pptx")

# Create content
content = SlideContent(items=[
    BlockContent(template="nombre_cliente", content="Alberto's Business S.L"),
    BlockContent(template="nombre_proveedor", content="Powered by JGM"),
])

# Fill template
writer = PowerPointWriter()
writer.fill_template("src/tools/powerpoint/my_template.pptx", content, analysis, "src/tools/powerpoint/test_alberto.pptx")

print("✓ Done! Open output_test.pptx")