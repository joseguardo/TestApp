The goal of this README is to build a set of tools that allows us to create, edit and format Powerpoint slides. 
Since I am want to use python-pptx I am going to describe the features that I want to implement into the tool set. 
Your task will be to build the tools and generate a bunch of tests that should allow me to built my definitive powerpoint tool. 

## My Use Cases

The main Use Case will be working with PowerPoint templates, where I will try to automatize aroung a 70% of its generation. 
Therefor I need a system that allows me to identify which objects, shapes, parts of ech slide of the presentation are part of the fields that need to be automatized and which part is fixed. 

Since this is the use case everything needs to be built around these ideas: 
- If I am going to automatize the generation of powerpoints how do I try make the user only focus on the final 30% of content, which won't be automatable. 
- If I am going to work with corporate templates, how do I manage to first understand the underlaying style, respect it as much as possible and homogenize the presentation so that it is a well suited pptx that clearly is just an evolution of the template.  
- The goal is that the user's learning curve grows as fast as possible by focusing only on essential tasks and added value steps.




## python-pptx: creating, reading, and updating .pptx files

### Philosophy

python-pptx aims to broadly support the PowerPoint format (PPTX, PowerPoint 2007 and later), but its primary commitment is to be industrial-grade, that is, suitable for use in a commercial setting. Maintaining this robustness requires a high engineering standard which includes a comprehensive two-level (e2e + unit) testing regimen. This discipline comes at a cost in development effort/time, but we consider reliability to be an essential requirement.

#### Presentations

from pptx import Presentation

Presentations: are objects which is the root of a graph containing the components that constitute a presentation, e.g. slides, shapes, etc. All existing presentation components are referenced by traversing the graph and new objects are added to the graph by calling a method on that object’s container

**python-pptx Presentation API — Key Code Snippets & Components**

***

### 1. **Opening a Presentation**

```python
from pptx import Presentation

prs = Presentation('path_to_pptx_file')
```

- Loads a `.pptx` file or a default template if no file is provided.

***

### 2. **Accessing Slides and Shapes**

```python
# Get reference to first shape in first slide
sp = prs.slides[0].shapes[0]

# Add a picture shape to slide
pic = sld.shapes.add_picture(path, x, y, cx, cy)
```

***

### 3. **Core API Components**

#### **Key Properties and Methods**
```python
prs.core_properties            # Read/write access to document metadata
prs.notes_master               # Access notes master (creates if missing)
prs.save(file)                 # Save the presentation to a file or object
prs.slide_height               # Height of slides (EMU units)
prs.slide_width                # Width of slides (EMU units)
prs.slide_layouts              # Layouts from first slide master
prs.slide_master               # Shortcut to first slide master
prs.slide_masters              # Collection of slide masters
prs.slides                     # Collection of slides
```

***

### 4. **CoreProperties Object**

Read/write access to document properties:
```python
props = prs.core_properties

props.author             # string
props.category           # string
props.comments           # string
props.content_status     # string
props.created            # datetime
props.identifier         # string
props.keywords           # string
props.language           # string
props.last_modified_by   # string
props.last_printed       # datetime
props.modified           # datetime
props.revision           # int
props.subject            # string
props.title              # string
props.version            # string
```

***

### **Notes**

- Typically, you interact through containers and their properties/methods (not by directly constructing objects).
- Most string properties are limited to 255 characters.
- Date properties are UTC and use `datetime.datetime`.
- Revision values are not auto-incremented by python-pptx.

***

**Table of Contents**

- Presentation function usage
- Presentation object API
- CoreProperties object API

***

**Useful Links**

- GitHub, PyPI, Issue Tracker

***

This summary keeps the essential code usage patterns visible for practical reference.[1]

[1](https://python-pptx.readthedocs.io/en/latest/api/presentation.html#presentation-function)


2. Slides

### 1. Slides (`pptx.slide.Slides`)
- Accessed via the `.slides` property of a `Presentation` object.
- Behaves like a list: supports indexed access, `len()`, and iteration.

#### Example: Adding a Slide
```python
from pptx import Presentation

prs = Presentation()
slide_layout = prs.slide_layouts[0]  # Choose a layout
slide = prs.slides.add_slide(slide_layout)
```

#### Other Useful Methods
- `get(slide_id, default=None)`: Returns the slide with the given `slide_id`, or `default` if not found.
- `index(slide)`: Returns the index of the given `slide` object.

***

### 2. Slide (`pptx.slide.Slide`)
- Represents a single slide within a presentation.
- Provides access to:
  - `background`: Slide background object.
  - `element`: Underlying lxml element.
  - `follow_master_background`: Boolean, background inheritance.
  - `has_notes_slide`: Checks if notes slide exists.
  - `name`: Slide internal name.
  - `notes_slide`: Gets or creates notes slide object.
  - `placeholders`: Sequence of placeholders.
  - `shapes`: Sequence of shapes on the slide.
  - `slide_id`: Unique int for each slide in the presentation.
  - `slide_layout`: The layout this slide uses.

#### Example: Accessing Slide Shapes
```python
for shape in slide.shapes:
    print(shape.name)
```

***

### 3. SlideLayouts (`pptx.slide.SlideLayouts`)
- Accessed via `.slide_layouts` on `Presentation` (or `SlideMaster`) objects.

#### Example: Getting a Layout by Name
```python
layout = prs.slide_layouts.get_by_name("Title Slide")
```

#### Other Useful Methods
- `index(slide_layout)`: Index of a given layout.
- `remove(slide_layout)`: Remove a layout, unless in use.

***

### 4. SlideLayout (`pptx.slide.SlideLayout`)
- Represents a single layout; provides:
  - `placeholders`: All placeholders for the layout.
  - `shapes`: All shapes on the layout.
  - `slide_master`: The master this layout belongs to.
  - `used_by_slides`: Slides using this layout.

***

### 5. SlideMasters (`pptx.slide.SlideMasters`)
- Collection accessed via `prs.slide_masters`.

#### Example: Accessing the First Master
```python
master = prs.slide_master
```
- `.slide_layouts` for layouts under a master.

***

### 6. SlidePlaceholders (`pptx.shapes.shapetree.SlidePlaceholders`)
- Collection of all placeholder shapes on a slide.
- Supports dictionary-like access by `idx`.

***

### 7. NotesSlide (`pptx.slide.NotesSlide`)
- Represents notes for a slide.
- Provides:
  - `background`, `element`, `name`
  - `notes_placeholder`: The actual notes text
  - `notes_text_frame`: The text frame in the notes placeholder
  - `shapes`, `placeholders` for the notes slide

***

**Quick Reference Table of Contents**

- [`Slides`](#1-slides-pptxslideslides-)
- [`Slide`](#2-slide-pptxslideslide-)
- [`SlideLayouts`](#3-slidelayouts-pptxslideslidelayouts-)
- [`SlideLayout`](#4-slidelayout-pptxslideslidelayout-)
- [`SlideMasters`](#5-slidemasters-pptxslideslidemasters-)
- [`SlidePlaceholders`](#6-slideplaceholders-pptxshapesshapetreeslideplaceholders-)
- [`NotesSlide`](#7-notesslide-pptxslidenotesslide-)

***

**Resource Links**
- [python-pptx on GitHub](http://github.com/scanny/python-pptx)
- [python-pptx on PyPI](http://pypi.python.org/pypi/python-pptx)

[1](https://python-pptx.readthedocs.io/en/latest/api/slides.html#slides-objects)


3. Shapes

**Markdown Summary: Essential Features & Code Snippets from python-pptx Shapes API**[1]

***

### 1. `SlideShapes`: Collection of Shapes on a Slide
- Accessed as `.shapes` property of a `Slide`
- Behaves like a sequence: supports indexed access, `len()`, iteration
- **Common shape-adding methods:**

```python
# Add a picture
slide.shapes.add_picture(image_file, left, top, width, height)

# Add a textbox
slide.shapes.add_textbox(left, top, width, height)

# Add a shape (e.g., rectangle)
from pptx.enum.shapes import MSO_SHAPE
slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)

# Add a chart (returns a GraphicFrame)
slide.shapes.add_chart(chart_type, x, y, cx, cy, chart_data)
```

***

### 2. `GroupShapes`: Shapes Within a Group
- Accessed via `.shapes` property of a `GroupShape`
- **Add shapes to the group:**
```python
group_shape = slide.shapes.add_group_shape()
group_shape.shapes.add_shape(MSO_SHAPE.ELLIPSE, left, top, width, height)
```

***

### 3. Shape Objects: Universal Properties & Methods
- `shape.height`, `shape.width`, `shape.left`, `shape.top`: size and position (in EMU)
- `shape.text`, `shape.text_frame`: access and set text in text-capable shapes
- `shape.shadow`, `shape.rotation`, `shape.line`, `shape.fill`: graphical formatting
- `shape_type`: classified by `MSO_SHAPE_TYPE`
- `shape.has_chart`, `shape.has_table`, `shape.has_text_frame`

```python
if shape.has_text_frame:
    shape.text = "My Text"

shape.rotation = 45.0  # degrees clockwise
```

***

### 4. AutoShapes: Specific Features
- Properties: `auto_shape_type`, `adjustments`, `fill`, `line`
- **Set text and style:**

```python
shape.text = "Hello world"
shape.fill.solid()
shape.fill.fore_color.rgb = RGBColor(0xFF, 0x00, 0x00)
```
- Adjust geometry (rounded corners, etc.) via `shape.adjustments[index]`

***

### 5. Connector Shapes
- Use for lines linking objects; types: straight, elbow, curve
```python
from pptx.enum.shapes import MSO_CONNECTOR
slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, begin_x, begin_y, end_x, end_y)
```
- Experimental: can connect to other shapes via `begin_connect()`, `end_connect()`

***

### 6. FreeformBuilder: Custom Geometry
- Used for custom, hand-drawn shapes
```python
builder = slide.shapes.build_freeform()
builder.add_line_segments([(0,0), (100,100), (200,100)])
freeform_shape = builder.convert_to_shape()
```

***

### 7. Picture Objects
- Picture-specific features include cropping (`crop_left`, `crop_top`, etc.)
- Access image and its properties via `shape.image`

***

### 8. GraphicFrame: For Tables, Charts, SmartArt
- Contains tables (`shape.has_table`), charts (`shape.has_chart`), smart art, media

***

### 9. GroupShape: Groups of Shapes
- Acts as a container; cannot contain text itself but child shapes can have text

***

**Summary Table of Builder Methods for Adding Shapes**

| Method | Usage |
|--------|-------|
| `add_picture` | Add image |
| `add_shape`   | Add auto-shape |
| `add_chart`   | Add chart |
| `add_connector` | Add connector line |
| `add_table`   | Add table |
| `add_textbox` | Add textbox |
| `add_group_shape` | Add group container |

***

**Resource Links**
- [python-pptx on GitHub](http://github.com/scanny/python-pptx)
- [python-pptx on PyPI](http://pypi.python.org/pypi/python-pptx)

[1](https://python-pptx.readthedocs.io/en/latest/api/shapes.html)




4. Placeholders


**Markdown Summary: Key Features & Code Snippets from the python-pptx Placeholders API**[1]

***

### What Are Placeholders?
- **Placeholders** are template shapes for content on slides, slide layouts, and slide masters.
- Different placeholder classes reflect their unique roles:
  - *MasterPlaceholder*: Appears on slide masters
  - *LayoutPlaceholder*: Appears on slide layouts, inherits from master
  - *ChartPlaceholder, PicturePlaceholder, TablePlaceholder*: Accept only charts, images, or tables

***

### Common Placeholder Properties and Methods

All placeholder classes share many shape properties (geometry, formatting, etc.), with attributes like:

```python
placeholder.height         # get/set height (EMU)
placeholder.left           # get/set left position (EMU)
placeholder.top            # get/set top position (EMU)
placeholder.width          # get/set width (EMU)
placeholder.shape_id       # unique among shapes on slide
placeholder.rotation       # degrees clock/counter-clockwise
placeholder.name           # shape name, e.g., 'Picture 7'
placeholder.text           # get/set all text as a single string
placeholder.text_frame     # TextFrame object for rich formatting
```

Formatting and Effects:
```python
placeholder.fill           # FillFormat object for background color
placeholder.line           # LineFormat object for border and effects
placeholder.shadow         # ShadowFormat object for shadow effects
```

Placeholder-specific:
```python
placeholder.placeholder_format.type   # PpPlaceholderType enum (e.g., CHART, PICTURE)
placeholder.is_placeholder           # Always True for placeholder objects
```

***

### Layout and Master Placeholders

**LayoutPlaceholder:**  
- Can inherit geometry/formatting from a master placeholder  
- Used for building layouts/templates

```python
layout_placeholder = slide_layout.placeholders[0]
print(layout_placeholder.placeholder_format.type)
```

***

### Content-Specific Placeholders

#### ChartPlaceholder

- Only accepts charts; provides special method for adding charts.

```python
from pptx.chart.data import ChartData
chart_data = ChartData()
chart_data.categories = ['A', 'B', 'C']
chart_data.add_series('Series 1', (1, 2, 3))
graphic_frame = chart_placeholder.insert_chart(chart_type, chart_data)
chart = graphic_frame.chart
```

#### PicturePlaceholder

- Accepts only images, supports cropping and image masking.

```python
placeholder_picture = picture_placeholder.insert_picture('image.jpg')
print(placeholder_picture.crop_left)
print(placeholder_picture.image.width)
```

#### TablePlaceholder

- Accepts only tables, insert with row/column count.

```python
graphic_frame = table_placeholder.insert_table(rows=3, cols=5)
table = graphic_frame.table
```

***

### Example: Setting and Getting Placeholder Text

```python
# Replace all text and formatting
placeholder.text = "Title\nSubtitle"
print(placeholder.text)
```

***

### Supporting Classes

#### PlaceholderGraphicFrame

- Holds a table, chart, or smart art inserted into a placeholder.
- Properties:
  - `.has_chart`, `.has_table`
  - `.chart`, `.table` (access corresponding objects)

#### PlaceholderPicture

- Image masked by an auto-shape; cropping supported
- `.crop_left`, `.crop_top`, etc.
- `.image` property to access image content

***

### Internal: _PlaceholderFormat

- Encapsulates properties specific to placeholders (type, idx, etc.).
- Access through `.placeholder_format`.

***

**Resource Links**
- [python-pptx on GitHub](http://github.com/scanny/python-pptx)
- [python-pptx on PyPI](http://pypi.python.org/pypi/python-pptx)
- [Full Documentation](https://python-pptx.readthedocs.io/en/latest/api/placeholders.html)

[1](https://python-pptx.readthedocs.io/en/latest/api/placeholders.html)

