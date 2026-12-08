from hydrus.core import HydrusConstants as HC
from hydrus.core import HydrusSerialisable

from hydrus.client.executables import ClientExecutableActualCall
from hydrus.client.executables import ClientExecutableCallableSockets
from hydrus.client.executables import ClientExecutablePipelines

def GetDefaultOpenExternally() -> list[ ClientExecutableCallableSockets.CallableSocket ]:
    
    input_parameter_processing_rules = [
        ClientExecutableActualCall.LocalProcessCallInputParameterProcessingRule(
            ClientExecutablePipelines.PARAMETER_TYPE_FILE_PATH,
            '%path%'
        )
    ]
    
    callables = []
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessDefaultLaunchFile()
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'Default OS File Launch',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE,
        actual_call = actual_call
    )
    
    callables.append( ( True, call ) )
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessCall(
        executable_path = 'xdg-open',
        executable_parameter_templates = [ '%path%' ],
        input_parameter_processing_rules = input_parameter_processing_rules
    )
    
    actual_call.SetThisIsAPotentiallyLongLivedExternalGuy( True )
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'xdg-open',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE,
        actual_call = actual_call
    )
    
    callables.append( ( HC.PLATFORM_LINUX, call ) )
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessCall(
        executable_path = 'gio',
        executable_parameter_templates = [ 'open', '%path%' ],
        input_parameter_processing_rules = input_parameter_processing_rules
    )
    
    actual_call.SetThisIsAPotentiallyLongLivedExternalGuy( True )
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'gio open (Gnome)',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE,
        actual_call = actual_call
    )
    
    callables.append( ( HC.PLATFORM_LINUX, call ) )
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessCall(
        executable_path = 'kioclient',
        executable_parameter_templates = [ 'exec', '%path%' ],
        input_parameter_processing_rules = input_parameter_processing_rules
    )
    
    actual_call.SetThisIsAPotentiallyLongLivedExternalGuy( True )
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'kioclient exec (KDE)',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE,
        actual_call = actual_call
    )
    
    callables.append( ( HC.PLATFORM_LINUX, call ) )
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessCall(
        executable_path = 'firefox',
        executable_parameter_templates = [ '%path%' ],
        input_parameter_processing_rules = input_parameter_processing_rules
    )
    
    actual_call.SetThisIsAPotentiallyLongLivedExternalGuy( True )
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'firefox (file path)',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE,
        actual_call = actual_call
    )
    
    callables.append( ( HC.PLATFORM_LINUX or HC.PLATFORM_WINDOWS, call ) )
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessCall(
        executable_path = 'google-chrome',
        executable_parameter_templates = [ '%path%' ],
        input_parameter_processing_rules = input_parameter_processing_rules
    )
    
    actual_call.SetThisIsAPotentiallyLongLivedExternalGuy( True )
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'chrome (file path)',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE,
        actual_call = actual_call
    )
    
    callables.append( ( HC.PLATFORM_LINUX, call ) )
    
    #
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessCall(
        executable_path = 'chrome',
        executable_parameter_templates = [ '%path%' ],
        input_parameter_processing_rules = input_parameter_processing_rules
    )
    
    actual_call.SetThisIsAPotentiallyLongLivedExternalGuy( True )
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'chrome (file path) (Windows)',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE,
        actual_call = actual_call
    )
    
    callables.append( ( HC.PLATFORM_WINDOWS, call ) )
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessCall(
        executable_path = 'open',
        executable_parameter_templates = [ '-a', 'Firefox', '%path%' ],
        input_parameter_processing_rules = input_parameter_processing_rules
    )
    
    actual_call.SetThisIsAPotentiallyLongLivedExternalGuy( True )
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'firefox (file path) (macOS)',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE,
        actual_call = actual_call
    )
    
    callables.append( ( HC.PLATFORM_MACOS, call ) )
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessCall(
        executable_path = 'open',
        executable_parameter_templates = [ '-a', 'Google Chrome', '%path%' ],
        input_parameter_processing_rules = input_parameter_processing_rules
    )
    
    actual_call.SetThisIsAPotentiallyLongLivedExternalGuy( True )
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'chrome (file path) (macOS)',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE,
        actual_call = actual_call
    )
    
    callables.append( ( HC.PLATFORM_MACOS, call ) )
    
    return callables
    

def GetDefaultOpenURL() -> list[ ClientExecutableCallableSockets.CallableSocket ]:
    
    input_parameter_processing_rules = [
        ClientExecutableActualCall.LocalProcessCallInputParameterProcessingRule(
            ClientExecutablePipelines.PARAMETER_TYPE_URL,
            '%url%'
        )
    ]
    
    callables = []
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessDefaultLaunchURL()
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'Default OS URL Launch',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_URL,
        actual_call = actual_call
    )
    
    callables.append( ( True, call ) )
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessCall(
        executable_path = 'firefox',
        executable_parameter_templates = [ '%url%' ],
        input_parameter_processing_rules = input_parameter_processing_rules
    )
    
    actual_call.SetThisIsAPotentiallyLongLivedExternalGuy( True )
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'firefox (URL)',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_URL,
        actual_call = actual_call
    )
    
    callables.append( ( HC.PLATFORM_LINUX or HC.PLATFORM_WINDOWS, call ) )
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessCall(
        executable_path = 'google-chrome',
        executable_parameter_templates = [ '%url%' ],
        input_parameter_processing_rules = input_parameter_processing_rules
    )
    
    actual_call.SetThisIsAPotentiallyLongLivedExternalGuy( True )
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'chrome (URL)',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_URL,
        actual_call = actual_call
    )
    
    callables.append( ( HC.PLATFORM_LINUX, call ) )
    
    #
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessCall(
        executable_path = 'chrome',
        executable_parameter_templates = [ '%url%' ],
        input_parameter_processing_rules = input_parameter_processing_rules
    )
    
    actual_call.SetThisIsAPotentiallyLongLivedExternalGuy( True )
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'chrome (URL) (Windows)',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_URL,
        actual_call = actual_call
    )
    
    callables.append( ( HC.PLATFORM_WINDOWS, call ) )
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessCall(
        executable_path = 'open',
        executable_parameter_templates = [ '-a', 'Firefox', '%url%' ],
        input_parameter_processing_rules = input_parameter_processing_rules
    )
    
    actual_call.SetThisIsAPotentiallyLongLivedExternalGuy( True )
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'firefox (URL) (macOS)',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_URL,
        actual_call = actual_call
    )
    
    callables.append( ( HC.PLATFORM_MACOS, call ) )
    
    #
    
    actual_call = ClientExecutableActualCall.LocalProcessCall(
        executable_path = 'open',
        executable_parameter_templates = [ '-a', 'Google Chrome', '%url%' ],
        input_parameter_processing_rules = input_parameter_processing_rules
    )
    
    actual_call.SetThisIsAPotentiallyLongLivedExternalGuy( True )
    
    call = ClientExecutableCallableSockets.CallableSocket(
        'chrome (URL) (macOS)',
        pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_URL,
        actual_call = actual_call
    )
    
    callables.append( ( HC.PLATFORM_MACOS, call ) )
    
    return callables
    

def GetDefaultMetadataForSingleFile():
    
    callables = []
    
    deserialisation_context = HydrusSerialisable.DeserialisationContext( False, { HydrusSerialisable.SERIALISABLE_TYPE_EXECUTABLE_CALLABLE_SOCKET } )
    
    callable_socket = HydrusSerialisable.CreateFromString(
        '[156, "gallery-dl md5 lookup example", 2, ["685178075a285e9af7f60fc0f600d71f80d3c67f82932a6707188cf16cc973bb", 4, [157, 3, ["gallery-dl", ["-J", "https://safebooru.org/index.php?page=post&s=list&tags=md5%3a||||md5||||"], [26, 3, [[2, [159, 1, [7, "||||md5||||", [84, 1, [26, 3, []]]]]]]], 15, false, 1, "stdout", "utf-8", 1, "stdout"]], [58, "response parser", 3, ["response parser", "7a32be378160084c48fb76acb3cfb37177da322239ca344431f0bec52bc8a677", [55, 2, [[], "example string"]], [26, 3, []], [26, 3, [[2, [30, 7, ["file url of first result", 7, [31, 4, [[[2, 0], [2, 1], [0, [51, 1, [0, "file_url", null, null, "file_url"]]]], 0, "", [84, 1, [26, 3, []]]]], [7, 50]]]], [2, [30, 7, ["get tags of first result", 0, [31, 4, [[[2, 0], [2, 1], [0, [51, 1, [0, "tags", null, null, "tags"]]]], 0, "", [84, 1, [26, 3, [[2, [83, 2, [" ", null]]]]]]]], null]]], [2, [30, 7, ["get tags of first result (list)", 0, [31, 4, [[[2, 0], [2, 1], [0, [51, 1, [0, "tags", null, null, "tags"]]], [1, null]], 0, "", [84, 1, [26, 3, []]]]], null]]], [2, [30, 7, ["md5 of first result", 15, [31, 4, [[[2, 0], [2, 1], [0, [51, 1, [0, "md5", null, null, "md5"]]]], 0, "", [84, 1, [26, 3, []]]]], ["md5", "hex"]]]], [2, [30, 7, ["source url of first result", 7, [31, 4, [[[2, 0], [2, 1], [0, [51, 1, [0, "source", null, null, "source"]]]], 0, "", [84, 1, [26, 3, []]]]], [8, 50]]]]]], [], {}]]]]',
        deserialisation_context,
    )
    
    callables.append( ( True, callable_socket ) )
    
    return callables
    

def GetAllDefaultCallableSockets( filter_by_platform: bool ):
    
    external_platforms_and_callable_sockets = list( GetDefaultOpenExternally() )
    external_platforms_and_callable_sockets.extend( GetDefaultOpenURL() )
    external_platforms_and_callable_sockets.extend( GetDefaultMetadataForSingleFile() )
    
    if filter_by_platform:
        
        external_callable_sockets = [ call for ( my_platform, call ) in external_platforms_and_callable_sockets if my_platform ]
        
    else:
        
        external_callable_sockets = [ call for ( my_platform, call ) in external_platforms_and_callable_sockets ]
        
    
    return external_callable_sockets
    
