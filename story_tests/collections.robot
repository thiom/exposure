*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application And Add Photos

*** Keywords ***
Reset Application And Add Photos
    Reset Application
    Submit Registration  maija  ${PASSWORD}  ${PASSWORD}
    Add Photo  First photo
    Add Photo  Second photo

Create Collection
    [Arguments]  ${title}=Night walks  ${description}=Evenings by the sea
    Open New Collection Form
    Fill Text  id=title  ${title}
    Fill Text  id=description  ${description}
    Click  button.add-plus >> nth=0
    Click  button.add-plus >> nth=0
    Click  button[name="save"]
    Get Url  matches  ${HOME_URL}/collection/\\d+$

Open New Collection Form
    Click  .nav-left >> text=add
    Click  .add-tabs >> text=collections
    Get Url  ==  ${HOME_URL}/collection_draft

*** Test Cases ***
User can create a collection
    Open New Collection Form
    # the photos to pick from are centered on the page with a small plus sign
    # on their right
    ${photo}=  Get BoundingBox  .pick-row img >> nth=0
    ${plus}=  Get BoundingBox  button.add-plus >> nth=0
    ${page_width}=  Get Property  .top-bar  clientWidth
    Should Be True  abs(${photo}[x] + ${photo}[width] / 2 - ${page_width} / 2) < 2
    Should Be True  ${photo}[x] + ${photo}[width] < ${plus}[x]
    Should Be True  abs(${plus}[width] - 2.8 * 16) < 1
    # "in this collection" is as wide as the photos, and the "your photos"
    # heading starts at their left edge
    ${selected}=  Get BoundingBox  .in-collection
    ${heading}=  Get BoundingBox  .your-photos h2
    Should Be True  abs(${selected}[x] - ${photo}[x]) < 1
    Should Be True  abs(${selected}[width] - ${photo}[width]) < 1
    Should Be True  abs(${heading}[x] - ${photo}[x]) < 1
    # the line above "your photos" is drawn with ::before, as wide as the photos
    ${line}=  Evaluate JavaScript  .your-photos
    ...  (e) => { const s = getComputedStyle(e, "::before"); const r = e.getBoundingClientRect();
    ...  return [r.left + parseFloat(s.left), r.right - parseFloat(s.right)]; }
    Should Be True  abs(${line}[0] - ${photo}[x]) < 1
    Should Be True  abs(${line}[1] - ${photo}[x] - ${photo}[width]) < 1
    Fill Text  id=title  Night walks
    Click  button.add-plus >> nth=0
    Get Text  id=selected  *=  in this collection (1 / 50)
    Get Element Count  button.add-plus  ==  1
    # the typed title is kept when a photo is added
    Get Property  id=title  value  ==  Night walks
    Click  button.add-plus
    Get Element Count  button.add-plus  ==  0
    Click  button[name="save"]
    Get Text  .collection-header h1  ==  Night walks
    Get Element Count  .photo-list img  ==  2

Creating a collection without photos fails
    Open New Collection Form
    Fill Text  id=title  Empty
    Click  button[name="save"]
    Get Url  ==  ${HOME_URL}/collection_draft
    Get Text  .flash  *=  Add at least one photo

User can reorder and rename a collection
    Create Collection
    ${first}=  Get Attribute  .photo-list img >> nth=0  alt
    Click  .collection-header >> text=edit
    Click  button[name="up"]:not([disabled])
    Fill Text  id=title  Night walks 2
    Click  button[name="save"]
    Get Text  .collection-header h1  ==  Night walks 2
    Get Attribute  .photo-list img >> nth=1  alt  ==  ${first}

New collection is shown on latest collections and can be searched
    Create Collection
    Go To  ${HOME_URL}/latest
    Click  .tabs >> text=collections
    Get Url  ==  ${HOME_URL}/collections
    Get Text  .collection-card  *=  Night walks
    Get Text  .collection-card  *=  by maija
    Fill Text  id=query  by the sea
    Click  input[value="search"]
    Get Element Count  .collection-card  ==  1
    Fill Text  id=query  mountains
    Click  input[value="search"]
    Get Text  .empty  ==  No collections found.

User can delete a collection
    Create Collection
    Click  .collection-header >> text=edit
    Click  text=delete collection
    Click  input[name="remove"]
    Get Url  matches  ${HOME_URL}/user/\\d+/collections$
    Get Text  .empty  *=  You have not created any collections yet
    # the photos are not deleted with the collection
    Click  .tabs >> text=photos
    Get Element Count  .photo-list img  ==  2

Unfinished collection is kept when switching tabs and cancel discards it
    Open New Collection Form
    Fill Text  id=title  Unfinished
    Click  button.add-plus >> nth=0
    Click  .add-tabs >> text=photos
    Get Url  ==  ${HOME_URL}/new_photo
    Click  .add-tabs >> text=collections
    Get Property  id=title  value  ==  Unfinished
    Get Text  id=selected  *=  in this collection (1 / 50)
    Click  button[name="cancel"]
    Get Url  matches  ${HOME_URL}/user/\\d+/collections$
    Click  .nav-left >> text=add
    Click  .add-tabs >> text=collections
    Get Property  id=title  value  ==  ${EMPTY}
