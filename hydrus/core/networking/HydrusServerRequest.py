from twisted.web.server import Request

from hydrus.core import HydrusConstants as HC
from hydrus.core import HydrusData
from hydrus.core import HydrusTemp
from hydrus.core import HydrusTime
from hydrus.core.networking import HydrusNetworkVariableHandling

class HydrusRequest( Request ):
    
    def __init__( self, *args, **kwargs ):
        
        super().__init__( *args, **kwargs )
        
        self.start_time = HydrusTime.GetNowPrecise()
        self.parsed_request_args = HydrusNetworkVariableHandling.ParsedRequestArguments()
        self.hydrus_response_context = None
        self.is_hydrus_user_agent: bool = False
        self.hydrus_account = None
        self.client_api_permissions = None
        self.disconnect_callables = []
        self.preferred_mime = HC.APPLICATION_JSON
        self.disconnected = False
        
        self.profile_result = None
        
        self.temp_file_info: tuple[ int, str ] | None = None
        
    
    def __del__( self ):
        
        if self.temp_file_info is not None:
            
            ( os_file_handle, temp_path ) = self.temp_file_info
            
            HydrusTemp.CleanUpTempPath( os_file_handle, temp_path )
            
            self.temp_file_info = None
            
        
    
    def IsGET( self ):
        
        return self.method == b'GET'
        
    
    def IsHEAD( self ):
        
        return self.method == b'HEAD'
        
    
    def IsPOST( self ):
        
        return self.method == b'POST'
        
    

class HydrusRequestLogging( HydrusRequest ):
    
    def finish( self ):
        
        HydrusRequest.finish( self )
        
        host = self.getHost()
        
        if self.hydrus_response_context is not None:
            
            status_text = str( self.hydrus_response_context.GetStatusCode() )
            
        elif hasattr( self, 'code' ):
            
            status_text = str( self.code )
            
        else:
            
            status_text = '200'
            
        
        message = str( host.port ) + ' ' + str( self.method, 'utf-8' ) + ' ' + str( self.path, 'utf-8' ) + ' ' + status_text + ' in ' + HydrusTime.TimeDeltaToPrettyTimeDelta( HydrusTime.GetNowPrecise() - self.start_time )
        
        HydrusData.Print( message )
        
