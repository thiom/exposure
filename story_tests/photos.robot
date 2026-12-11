*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application And Log In

*** Keywords ***
Reset Application And Log In
    Reset Application
    Submit Registration  maija  ${PASSWORD}  ${PASSWORD}

*** Test Cases ***
User can add a photo with details and tags
    ${photo_id}=  Add Photo  Lake at dawn  tags=lake, morning  camera=Sony a7 IV
    ...           focal_length=24
    Get Text  .tag-rows  *=  \#lake
    Get Text  .tag-rows  *=  \#morning
    Click  text=done
    Get Url  ==  ${HOME_URL}/photo/${photo_id}
    Get Text  .photo-info  *=  Lake at dawn
    Get Text  .details  *=  Sony a7 IV
    Get Text  .details  *=  24 mm
    Get Text  .tags  *=  \#lake

User can edit the description of a photo
    ${photo_id}=  Add Photo  Lake at dawn
    Go To  ${HOME_URL}/photo/${photo_id}
    Click  .photo-info >> text=edit
    Fill Text  id=description  Lake at dusk
    Click  input[value="save"]
    Get Url  ==  ${HOME_URL}/photo/${photo_id}
    Get Text  .photo-info .description  ==  Lake at dusk

Clicking the photo shows it in full screen and clicking again closes it
    ${photo_id}=  Add Photo  Lake at dawn
    Go To  ${HOME_URL}/photo/${photo_id}
    Get Element States  .photo-full  contains  hidden
    Click  .photo-zoom
    Get Element States  .photo-full  contains  visible
    ${viewport}=  Get Viewport Size
    ${image}=  Get BoundingBox  .photo-full img
    Should Be True  ${image}[y] >= 0 and ${image}[y] + ${image}[height] <= ${viewport}[height]
    Should Be True  ${image}[x] >= 0 and ${image}[x] + ${image}[width] <= ${viewport}[width]
    Click  .photo-full
    Get Element States  .photo-full  contains  hidden

User can choose classes for a photo and change them
    Go To  ${HOME_URL}/new_photo
    Upload File By Selector  id=image  ${PHOTO}
    Fill Text  id=description  Old barn
    Check Checkbox  label.checkbox:has-text("landscape") >> input
    Check Checkbox  label.checkbox:has-text("architecture") >> input
    Check Checkbox  label.checkbox:has-text("film") >> input
    Click  input[type="submit"]
    Click  text=done
    Get Text  .details  *=  landscape, architecture
    Get Text  .details  *=  film
    Click  .photo-info >> text=edit
    Get Checkbox State  label.checkbox:has-text("film") >> input  ==  checked
    Uncheck Checkbox  label.checkbox:has-text("film") >> input
    Check Checkbox  label.checkbox:has-text("digital") >> input
    Check Checkbox  label.checkbox:has-text("black and white") >> input
    Click  input[value="save"]
    Get Text  .details  *=  digital
    Get Text  .details  *=  black and white
    Get Text  .details  not contains  film

User can delete a photo
    ${photo_id}=  Add Photo
    Go To  ${HOME_URL}/edit_photo/${photo_id}
    Click  a >> text=delete photo
    Click  input[name="remove"]
    Get Url  matches  ${HOME_URL}/user/\\d+$
    Get Text  .empty  *=  You have not added any photos yet
    Go To  ${HOME_URL}/photo/${photo_id}
    Get Text  h1  ==  error 404
    Get Text  .error-message  *=  does not exist

Search finds a photo and back returns to the results
    Add Photo  Foggy harbour  tags=sea
    Add Photo  Red barn
    Go To  ${HOME_URL}/
    Fill Text  id=query  sea
    Click  input[value="search"]
    Get Url  ==  ${HOME_URL}/search?query=sea
    Get Element Count  .photo-list img  ==  1
    Click  .photo-list a
    Get Text  .photo-info .description  ==  Foggy harbour
    Click  .photo-info >> text=back
    Get Url  ==  ${HOME_URL}/search?query=sea

Search results are paginated and back returns to the same page
    FOR  ${i}  IN RANGE  21
        Add Photo  Lake ${i}
    END
    Go To  ${HOME_URL}/
    Fill Text  id=query  lake
    Click  input[value="search"]
    Get Element Count  .photo-list img  ==  20
    Get Text  .pagination  *=  1 / 2
    Click  .pagination >> text=older
    Get Url  ==  ${HOME_URL}/search/2?query=lake
    Get Element Count  .photo-list img  ==  1
    Click  .photo-list a
    Get Text  .photo-info .description  ==  Lake 0
    Click  .photo-info >> text=back
    Get Url  ==  ${HOME_URL}/search/2?query=lake

Link of the current page is underlined in the top bar
    Go To  ${HOME_URL}/
    Get Style  .nav-left >> text=latest  text-decoration-line  ==  none
    Click  .nav-left >> text=latest
    Get Style  .nav-left >> text=latest  text-decoration-line  ==  underline
    Get Style  .nav-left >> text=add  text-decoration-line  ==  none
    Click  .nav-left >> text=add
    Get Style  .nav-left >> text=add  text-decoration-line  ==  underline
    Get Style  .nav-left >> text=latest  text-decoration-line  ==  none
    Click  .nav-right >> text=maija
    Get Style  .nav-right >> text=maija  text-decoration-line  ==  underline

Tabs on the latest pages are in line with the add page and the search is centered below them
    Go To  ${HOME_URL}/new_photo
    ${add_tab}=  Get BoundingBox  .add-tabs a >> nth=0
    FOR  ${url}  IN  /latest  /collections
        Go To  ${HOME_URL}${url}
        ${tab}=  Get BoundingBox  .tabs a >> nth=0
        ${search}=  Get BoundingBox  .search-form
        Should Be True  abs(${tab}[x] - ${add_tab}[x]) < 1
        Should Be True  abs(${tab}[y] - ${add_tab}[y]) < 1
        ${page_width}=  Get Property  .top-bar  clientWidth
        Should Be True  abs(${search}[x] + ${search}[width] / 2 - ${page_width} / 2) < 1
        Should Be True  ${search}[y] > ${tab}[y] + ${tab}[height]
    END

All tags opens a box of all tags below the search, the most common first
    Add Photo  Lake at dawn  tags=lake, morning
    Add Photo  Lake at dusk  tags=lake
    Go To  ${HOME_URL}/latest
    ${search}=  Get BoundingBox  .search-form
    ${button}=  Get BoundingBox  .all-tags summary
    Should Be True  ${button}[x] > ${search}[x] + ${search}[width]
    Get Element States  .all-tags-box  contains  hidden
    Click  .all-tags summary
    Get Element States  .all-tags-box  contains  visible
    ${box}=  Get BoundingBox  .all-tags-box
    Should Be True  ${box}[y] > ${search}[y] + ${search}[height]
    Get Text  .all-tags-box li >> nth=0  *=  \#lake
    Get Text  .all-tags-box li >> nth=1  *=  \#morning
    ${search_after}=  Get BoundingBox  .search-form
    Should Be Equal  ${search}  ${search_after}
    Click  .all-tags-box >> text=\#morning
    Get Text  h1  *=  morning
    Go To  ${HOME_URL}/latest
    Click  .all-tags summary
    Click  .all-tags summary
    Get Element States  .all-tags-box  contains  hidden

Dark theme is chosen in the top bar and stays on other pages
    Go To  ${HOME_URL}/latest
    ${theme}=  Get Element  .themes
    ${user}=  Get Element  .nav-right >> text=maija
    ${theme_box}=  Get BoundingBox  ${theme}
    ${user_box}=  Get BoundingBox  ${user}
    Should Be True  ${theme_box}[x] + ${theme_box}[width] < ${user_box}[x]
    Get Style  .themes >> text=light  text-decoration-line  ==  underline
    Get Style  .themes >> text=dark  text-decoration-line  ==  none
    ${light_background}=  Get Style  body  background-color
    Click  .themes >> text=dark
    Get Url  ==  ${HOME_URL}/latest
    Get Style  .themes >> text=dark  text-decoration-line  ==  underline
    Get Style  .themes >> text=light  text-decoration-line  ==  none
    ${dark_background}=  Get Style  body  background-color
    Should Not Be Equal  ${light_background}  ${dark_background}
    Click  .nav-left >> text=add
    Get Style  body  background-color  ==  ${dark_background}
    Click  .themes >> text=light
    Get Style  body  background-color  ==  ${light_background}

Add link in the top bar opens the add page with tabs
    Go To  ${HOME_URL}/
    Get Element Count  .nav-right >> text=my photos  ==  0
    Click  .nav-left >> text=add
    Get Url  ==  ${HOME_URL}/new_photo
    Get Text  .add-tabs a.selected  ==  photos
    Get Text  h1  ==  add new photo
    ${photo_form}=  Get BoundingBox  .narrow h1
    Click  .add-tabs >> text=collections
    Get Url  ==  ${HOME_URL}/collection_draft
    Get Text  .add-tabs a.selected  ==  collections
    Get Text  h1  ==  new collection
    # the tabs are in the middle and the two forms are in line
    ${collection_form}=  Get BoundingBox  .collection-form-top h1
    Should Be True  abs(${photo_form}[x] - ${collection_form}[x]) < 1
    Should Be True  abs(${photo_form}[y] - ${collection_form}[y]) < 1
    ${tabs}=  Get BoundingBox  .add-tabs a >> nth=0
    ${last}=  Get BoundingBox  .add-tabs a >> nth=1
    ${page_width}=  Get Property  .top-bar  clientWidth
    Should Be True  abs(${tabs}[x] + ${last}[x] + ${last}[width] - ${page_width}) < 2

User page shows statistics and photos of the user
    Add Photo  Lake at dawn
    Click  text=done
    Click  .details >> text=maija
    Get Url  matches  ${HOME_URL}/user/\\d+$
    Get Text  h1  ==  maija
    Get Text  .user-statistics  *=  member since
    Get Text  .user-statistics  *=  photos
    Get Element Count  .photo-list img  ==  1
    Click  .tabs >> text=collections
    Get Text  .empty  *=  You have not created any collections yet.

Username in the top bar opens the own user page
    Go To  ${HOME_URL}/
    Click  .nav-right >> text=maija
    Get Url  matches  ${HOME_URL}/user/\\d+$
    Get Text  h1  ==  maija
