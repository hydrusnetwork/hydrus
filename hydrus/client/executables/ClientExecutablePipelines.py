from hydrus.core import HydrusConstants as HC

PARAMETER_TYPE_FILE_PATH = 0
PARAMETER_TYPE_FILE_LOCAL_PATH_URI = 1
PARAMETER_TYPE_URL = 2
PARAMETER_TYPE_FILE_PATHS = 3
PARAMETER_TYPE_FILE_LOCAL_PATH_URIS = 4
PARAMETER_TYPE_FILE_HASH_SHA256 = 5
PARAMETER_TYPE_FILE_FILE_ID = 6
PARAMETER_TYPE_FILE_HASH_MD5 = 7
PARAMETER_TYPE_FILE_HASH_SHA1 = 8
PARAMETER_TYPE_FILE_HASH_SHA512 = 9

RESPONSE_TYPE_IMPORTABLE_FILE = 0
RESPONSE_TYPE_MANDATORY_PARSABLE_METADATA = 1
RESPONSE_TYPE_OPTIONAL_PARSABLE_METADATA = 2

parameter_types_to_strs = {
    PARAMETER_TYPE_FILE_PATH: 'file path',
    PARAMETER_TYPE_FILE_PATHS: 'file paths',
    PARAMETER_TYPE_FILE_LOCAL_PATH_URI: 'file URI',
    PARAMETER_TYPE_FILE_LOCAL_PATH_URIS: 'file URIs',
    PARAMETER_TYPE_URL: 'URL',
    PARAMETER_TYPE_FILE_HASH_MD5 : 'file hash (md5)',
    PARAMETER_TYPE_FILE_HASH_SHA1 : 'file hash (sha1)',
    PARAMETER_TYPE_FILE_HASH_SHA256 : 'file hash (sha256)',
    PARAMETER_TYPE_FILE_HASH_SHA512 : 'file hash (sha512)',
    PARAMETER_TYPE_FILE_FILE_ID : 'file id',
}

parameter_types_to_example_values = {
    PARAMETER_TYPE_URL : [ 'https://somebooru.org/post/123456' ],
    PARAMETER_TYPE_FILE_HASH_MD5 : [ '0123456789abcdef0123456789abcdef' ],
    PARAMETER_TYPE_FILE_HASH_SHA1 : [ '0123456789abcdef0123456789abcdef01234567' ],
    PARAMETER_TYPE_FILE_HASH_SHA256 : [ '0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef' ],
    PARAMETER_TYPE_FILE_HASH_SHA512 : [ '0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef' ],
    PARAMETER_TYPE_FILE_FILE_ID : [ '123456' ]
}

if HC.PLATFORM_WINDOWS:
    
    parameter_types_to_example_values[ PARAMETER_TYPE_FILE_PATH ] = [ 'E:\\Hydrus_Files\\f89\\89...jpg' ]
    parameter_types_to_example_values[ PARAMETER_TYPE_FILE_PATHS ] = [ 'E:\\Hydrus_Files\\f88\\88...mp3', 'E:\\Hydrus_Files\\f12\\12...mp3', 'E:\\Hydrus_Files\\ffe\\fe...mp3' ]
    parameter_types_to_example_values[ PARAMETER_TYPE_FILE_LOCAL_PATH_URI ] = [ 'file://E:/Hydrus_Files/f89/89...jpg' ]
    parameter_types_to_example_values[ PARAMETER_TYPE_FILE_LOCAL_PATH_URIS ] = [ 'file://E:/Hydrus_Files/f88/88...mp3', 'file://E:/Hydrus_Files/f12/12...mp3', 'file://E:/Hydrus_Files/ffe/fe...mp3' ]
    
else:
    
    parameter_types_to_example_values[ PARAMETER_TYPE_FILE_PATH ] = [ '/home/me/hydrus_files/f89/89...jpg' ]
    parameter_types_to_example_values[ PARAMETER_TYPE_FILE_PATHS ] = [ '/home/me/hydrus_files/f88/88...mp3', '/home/me/hydrus_files/f12/12...mp3', '/home/me/hydrus_files/ffe/fe...mp3' ]
    parameter_types_to_example_values[ PARAMETER_TYPE_FILE_LOCAL_PATH_URI ] = [ 'file:///home/me/hydrus_files/f89/89...jpg' ]
    parameter_types_to_example_values[ PARAMETER_TYPE_FILE_LOCAL_PATH_URIS ] = [ 'file:///home/me/hydrus_files/f88/88...mp3', 'file:///home/me/hydrus_files/f12/12...mp3', 'file:///home/me/hydrus_files/ffe/fe...mp3' ]
    

parameter_types_to_default_token_names = {
    PARAMETER_TYPE_FILE_PATH: '%path%',
    PARAMETER_TYPE_FILE_PATHS: '%paths%',
    PARAMETER_TYPE_FILE_LOCAL_PATH_URI: '%path_uri%',
    PARAMETER_TYPE_FILE_LOCAL_PATH_URIS: '%paths_uri%',
    PARAMETER_TYPE_URL: '%url%',
    PARAMETER_TYPE_FILE_HASH_MD5: '%md5%',
    PARAMETER_TYPE_FILE_HASH_SHA1: '%sha1%',
    PARAMETER_TYPE_FILE_HASH_SHA256: '%hash%',
    PARAMETER_TYPE_FILE_HASH_SHA512: '%sha512%',
    PARAMETER_TYPE_FILE_FILE_ID: '%file_id%',
}

EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE = 1
EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_URL = 2
EXECUTABLE_PIPELINE_TYPE_SEND_MULTIPLE_FILES = 3
EXECUTABLE_PIPELINE_TYPE_GET_SINGLE_FILE_METADATA = 4

executable_pipeline_types_to_input_params = {
    EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE : [
        PARAMETER_TYPE_FILE_PATH,
        PARAMETER_TYPE_FILE_LOCAL_PATH_URI,
        PARAMETER_TYPE_FILE_HASH_MD5,
        PARAMETER_TYPE_FILE_HASH_SHA1,
        PARAMETER_TYPE_FILE_HASH_SHA256,
        PARAMETER_TYPE_FILE_HASH_SHA512,
        PARAMETER_TYPE_FILE_FILE_ID,
    ],
    EXECUTABLE_PIPELINE_TYPE_SEND_MULTIPLE_FILES : [
        PARAMETER_TYPE_FILE_PATHS,
        PARAMETER_TYPE_FILE_LOCAL_PATH_URIS,
    ],
    EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_URL : [
        PARAMETER_TYPE_URL,
    ],
    EXECUTABLE_PIPELINE_TYPE_GET_SINGLE_FILE_METADATA : [
        PARAMETER_TYPE_FILE_PATH,
        PARAMETER_TYPE_FILE_LOCAL_PATH_URI,
        PARAMETER_TYPE_FILE_HASH_MD5,
        PARAMETER_TYPE_FILE_HASH_SHA1,
        PARAMETER_TYPE_FILE_HASH_SHA256,
        PARAMETER_TYPE_FILE_HASH_SHA512,
        PARAMETER_TYPE_FILE_FILE_ID
    ]
}

executable_pipeline_types_to_response_types = {
    EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE : [],
    EXECUTABLE_PIPELINE_TYPE_SEND_MULTIPLE_FILES : [],
    EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_URL : [],
    EXECUTABLE_PIPELINE_TYPE_GET_SINGLE_FILE_METADATA : [
        RESPONSE_TYPE_MANDATORY_PARSABLE_METADATA
    ]
}

executable_response_types_to_strs = {
    RESPONSE_TYPE_IMPORTABLE_FILE : 'importable file',
    RESPONSE_TYPE_MANDATORY_PARSABLE_METADATA : 'parsable metadata',
    RESPONSE_TYPE_OPTIONAL_PARSABLE_METADATA : 'parsable metadata (optional)',
}

executable_pipeline_types_to_strs = {
    EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE : 'send single file',
    EXECUTABLE_PIPELINE_TYPE_SEND_MULTIPLE_FILES : 'send multiple files',
    EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_URL : 'send single URL',
    EXECUTABLE_PIPELINE_TYPE_GET_SINGLE_FILE_METADATA : 'get metadata for a single file',
}

executable_pipeline_types_to_desc_strs = {
    EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE : 'This tells the client how to open a file in another program.',
    EXECUTABLE_PIPELINE_TYPE_SEND_MULTIPLE_FILES : 'This tells the client how to open a "playlist" of multiple files in another program.',
    EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_URL : 'This tells the client how to open a URL in another program.',
    EXECUTABLE_PIPELINE_TYPE_GET_SINGLE_FILE_METADATA : 'This tells the client how to fetch tags or other metadata for a file. A tag suggestions system that worked via an AI auto-tagger would use this.'
}

def PipelineTypeExpectsToParse( pipeline_type: int ):
    
    parsing_gubbins = { RESPONSE_TYPE_MANDATORY_PARSABLE_METADATA, RESPONSE_TYPE_OPTIONAL_PARSABLE_METADATA }
    we_are_parsing = len( parsing_gubbins.intersection( executable_pipeline_types_to_response_types[ pipeline_type ] ) ) > 0
    
    return we_are_parsing
    
