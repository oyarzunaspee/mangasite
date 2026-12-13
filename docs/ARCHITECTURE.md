## 1. Application Overview
   
   ### 1.1 Purpose
   Web application that allows the user to browse a certain manga, organized into editions, volumes, chapters and filtering capabilities for an easier and faster location of the content the user has interest in. Especially created as a tool for analysis writers and fan artists looking for references within the source material with a simple and quick search.

### 1.2 Architecture System
The application follows a client-server architecture, it consists of four main components:

- __Frontend:__ React application responsible for rendering the user interface, navigation, and client-side state management.
- __Backend:__ FastAPI responsible for retrieving, filtering, and processing application data.
- __Database:__ MongoDB, used for persistent storage of manga metadata.
- __Storage:__ Image files are stored separately from the database and served through Cloudflare R2.

## 2. Backend Technology Stack

   - Python    (language)
   - FastAPI   (framework)
   - MongoDB   (database)
   - Pydantic  (serialization & validation)
   - Beanie    (ODM)

## 3. Backend Infrastructure

- Deployed on Vercel
- DNS and cache handled by Cloudflare
- FastAPI manages routing
- Beanie performs queries in MongoDB
- Backend reorganizes data with aggregations
- Pydantic serializes data
- Client browser requests image URLs returned by backend to Cloudflare R2

  ![](backend_structure.png)

## 4. Backend Components

   ### 4.1 Application Structure

   ```
    mangasite/
        ├── api/
        │   └── v1/
        │       ├── routes/
        │       │   ├── auth/               # twitter authentication (deprecated)
        │       │   ├── books/              # artbook and guidebook data
        │       │   │   ├── models.py       
        │       │   │   └── routes.py
        │       │   ├── ebegging/           # retrieves r2 billing data for donations
        │       │   │   └── routes.py
        │       │   ├── filter/             # aggregation and projection of manga data
        │       │   │   ├── models.py
        │       │   │   └── routes.py
        │       │   └── manga/              # handles ordered manga data
        │       │       ├── models.py
        │       │       ├── pipeline.py
        │       │       └── routes.py
        │       └── utils/                  # common utils used across routes
        │           ├── custom_beanie.py
        │           └── exception_handlers.py
        ├── main.py
        ├── connection.py                   # handles mongodb connection
        └── requirements.txt
```
    

   ###  4.2 Database Structure

   ![](models.png)

   <u>__Manga__</u>

   There are two types of Volume ("bunkoban" and "original" defined by the bool field .bunkoban) that contain the same Chapter list but organized in different amounts, a bunkoban Volume (Volume.bunkoban == True) has less Chapter items than an original Volume (Volume.bunkoban == False). For this reason, Page documents are the ones linked to a Volume and a Chapter. 

   ![](manga_logic.png)

   > __Volume__
   > - number   : volume number divided by sagas
   > - title    : volume title
   > - bunkoban : whether it's bunkoban or regular edition
   > - saga     : sub-division of volumes
   > - counter  : real volume number not divided by sagas
   >
   > __Chapter__
   > - number     : chapter number
   > - title      : chapter title
   > - arc        : arc to which the chapter belongs to
   > - characters : list of characters that appear in the chapter
   > - duel       : duel that takes place in the chapter
   > - jpn        : title in Japanese
   >
   > __Page__
   > - volume         : linked volume
   > - chapter        : linked chapter
   > - number         : page number
   > - volume_cover   : whether page is volume cover
   > - chapter_cover  : whether page is chapter cover
   > - author_notes   : whether page is author notes
   > - tarot          : whether page is tarot special
   > - game           : whether page is bonus game content
   > - extra_illust   : whether page is bonus illustration
   > - double         : whether page is a double page
   > - content        : whether page is actual chapter content
   
   <u>__Filter__</u>

Character is detailed as a separate document for filtering features in Manga and organizational purposes in Books.

   > __Character__
   > - short      : short version of the character's name as a keyword
   > - name       : full character name
   > - eng        : english version of the character's name
   > - alt        : short of character's other identity
   > - main       : whether it's a recurrent character (not one-time appearance)

<u>__Books__</u>

Books do not share data between its documents like Manga documents, so all data is stored within a single Book document. There are no filtering features in Books either, data is only used for organizational purposes.

> __Book__
> - type        : type of book
> - title       : book title
> - short       : short version of the title
> - jpn         : japanese title
> - publisher   : name of the publishing company
> - year        : year of publication
> - chapters    : list of chapters
> - pages       : list of pages


### 4.3 Aggregation Pipelines

 ![](pipeline.png)


### 4.4 API Structure

Except for the (deprecated) twitter authentication, only GET method is allowed across the app.

- v1/   : version 1

<u>__Auth:</u> /auth__ (deprecated)

- twitter
- twitter/callback
- [POST] authorize/

<u>__Manga:</u> /manga__

The query bool parameter bunkoban defines the type of Volume being requested in all endpoints.

- __/volumes__                            : Volume list with its corresponding Chapter List
- __/covers__                             : Page list filtered by Page.volume_cover == True
- __/chapter/{chapter_number}/pages__     : Page list filtered by corresponding Volume.bunkoban and Chapter.number
- __/chapter/{chapter_number}/compare__   : Page list filtered by Page.content == True, its corresponding Chapter.number and !Volume.bunkoban to compare pages between the two editions within the same chapter

<u>__Filter:</u> /filter__

- __/query__                    : Filter Volume, Chapter and Page by queries
- __/volume/{volume_counter}/chapters__  : When filtering by Volume, return corresponding Chapter list
- __/populate__                 : Returns distinct values of Volume.saga, Chapter.arc, Chapter.duel, Character list grouped by Character._group

<u>__Books:</u> /books__

- __/__                         : Book list
- __/{book_id}__                : Book detail

<u>__EBegging:</u> /ebegging__

- /summary                       : R2 billing summary to present for potential donations