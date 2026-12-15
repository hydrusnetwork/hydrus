from hydrus.core import HydrusData
from hydrus.core import HydrusExceptions
from hydrus.core import HydrusSerialisable

from hydrus.client import ClientThreading
from hydrus.client.executables import ClientExecutableActualCall
from hydrus.client.executables import ClientExecutablePipelines
from hydrus.client.executables import ClientExecutableResponses
from hydrus.client.parsing import ClientParsing

class CallableSocket(HydrusSerialisable.SerialisableBaseNamed):
    
    SERIALISABLE_TYPE = HydrusSerialisable.SERIALISABLE_TYPE_EXECUTABLE_CALLABLE_SOCKET
    SERIALISABLE_NAME = 'Executable Manager Callable Socket'
    SERIALISABLE_VERSION = 2
    
    def __init__( self, name: str, pipeline_type: int | None = None, actual_call: ClientExecutableActualCall.ActualCall | None = None ):
        
        super().__init__( name )
        
        if pipeline_type is None:
            
            pipeline_type = ClientExecutablePipelines.EXECUTABLE_PIPELINE_TYPE_SEND_SINGLE_FILE
            
        
        if actual_call is None:
            
            actual_call = ClientExecutableActualCall.LocalProcessCall()
            
        
        self._callable_key = HydrusData.GenerateKey()
        self._pipeline_type = pipeline_type
        self._actual_call = actual_call
        self._page_parser = ClientParsing.PageParser( 'response parser' )
        
    
    def _GetSerialisableInfo( self ):
        
        serialisable_callable_key = self._callable_key.hex()
        serialisable_actual_call = self._actual_call.GetSerialisableTuple()
        serialisable_page_parser = self._page_parser.GetSerialisableTuple()
        
        return (
            serialisable_callable_key,
            self._pipeline_type,
            serialisable_actual_call,
            serialisable_page_parser,
        )
        
    
    def _InitialiseFromSerialisableInfo( self, serialisable_info: object, deserialisation_context: HydrusSerialisable.DeserialisationContext ):
        
        (
            serialisable_callable_key,
            self._pipeline_type,
            serialisable_actual_call,
            serialisable_page_parser,
        ) = serialisable_info
        
        self._callable_key = bytes.fromhex( serialisable_callable_key )
        
        self._actual_call = HydrusSerialisable.CreateFromSerialisableTuple(
            serialisable_actual_call,
            deserialisation_context.DuplicateForNewWhitelist(
                {
                    HydrusSerialisable.SERIALISABLE_TYPE_EXECUTABLE_CALL_LOCAL_PROCESS_CALL,
                    HydrusSerialisable.SERIALISABLE_TYPE_EXECUTABLE_CALL_LOCAL_PROCESS_DEFAULT_LAUNCH_FILE,
                    HydrusSerialisable.SERIALISABLE_TYPE_EXECUTABLE_CALL_LOCAL_PROCESS_DEFAULT_LAUNCH_URL,
                }
            )
        )
        
        self._page_parser = HydrusSerialisable.CreateFromSerialisableTuple( serialisable_page_parser, deserialisation_context.DuplicateForNewWhitelist( { HydrusSerialisable.SERIALISABLE_TYPE_PAGE_PARSER } ) )
        
    
    def _UpdateSerialisableInfo( self, version: int, old_serialisable_info: object, deserialisation_context: HydrusSerialisable.DeserialisationContext ):
        
        if version == 1:
            
            (
                serialisable_callable_key,
                pipeline_type,
                serialisable_actual_call,
            ) = old_serialisable_info
            
            page_parser = ClientParsing.PageParser( 'response parser' )
            
            serialisable_page_parser = page_parser.GetSerialisableTuple()
            
            new_serialisable_info = (
                serialisable_callable_key,
                pipeline_type,
                serialisable_actual_call,
                serialisable_page_parser,
            )
            
            return ( 2, new_serialisable_info )
            
        
    
    def Call( self, input_params: dict[ int, str | list[ str ] ], job_status: ClientThreading.JobStatus | None = None ) -> ClientExecutableResponses.ExecutableCallResponse:
        
        response = self._actual_call.Call( input_params, job_status = job_status )
        
        if ClientExecutablePipelines.PipelineTypeExpectsToParse( self._pipeline_type ):
            
            try:
                
                response.parsed_posts = self._page_parser.Parse( {}, response.raw_parsable_response )
                
            except Exception as e:
                
                raise HydrusExceptions.ExecutableException( f'Unfortunately there was a problem parsing the response from the call: {e}' ) from e
                
            
        
        return response
        
    
    def CheckLooksOkForImport( self ):
        
        self._actual_call.CheckLooksOkForImport()
        
    
    def GenerateNewCallableKey( self ):
        
        self._callable_key = HydrusData.GenerateKey()
        
    
    def GetCall( self ):
        
        return self._actual_call
        
    
    def GetCallableKey( self ):
        
        return self._callable_key
        
    
    def GetIdAndName( self ):
        
        return HydrusSerialisable.IdAndName( object_id = self._callable_key, name = self._name )
        
    
    def GetPageParser( self ):
        
        return self._page_parser
        
    
    def GetPipelineType( self ):
        
        return self._pipeline_type
        
    
    def SetCallableKey( self, value: bytes ):
        
        self._callable_key = value
        
    
    def SetPageParser( self, page_parser: ClientParsing.PageParser ):
        
        self._page_parser = page_parser
        
    

HydrusSerialisable.SERIALISABLE_TYPES_TO_OBJECT_TYPES[ HydrusSerialisable.SERIALISABLE_TYPE_EXECUTABLE_CALLABLE_SOCKET ] = CallableSocket
