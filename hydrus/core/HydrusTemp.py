import os
import tempfile
import threading

from hydrus.core import HydrusConstants as HC
from hydrus.core import HydrusData
from hydrus.core import HydrusGlobals as HG
from hydrus.core import HydrusPaths
from hydrus.core import HydrusTime

TEMP_PATH_LOCK = threading.Lock()
IN_USE_TEMP_HANDLES_AND_PATHS = set()
IN_USE_TEMP_PATHS = set()

def CleanUpTempPath( os_file_handle, temp_path ):
    
    try:
        
        os.close( os_file_handle )
        
    except OSError:
        
        HydrusData.Print( f'Could not immediately close the temporary file {temp_path}; deferring.' )
        
        with TEMP_PATH_LOCK:
            
            IN_USE_TEMP_HANDLES_AND_PATHS.add( ( HydrusTime.GetNow(), os_file_handle, temp_path ) )
            
        
        return
        
    
    CleanUpTempPathDeleteTheClosedPath( temp_path )
    

def CleanUpTempPathDeleteTheClosedPath( temp_path, we_have_the_lock = False ):
    
    try:
        
        if HC.PLATFORM_WINDOWS:
            
            path_stat = os.stat( temp_path )
            
            # this can be needed on a Windows device
            HydrusPaths.TryToMakeFileWriteable( temp_path, path_stat )
            
        
        os.remove( temp_path )
        
    except OSError as e:
        
        HydrusData.Print( f'Could not immediately delete the temporary file {temp_path} ({e}); deferring.' )
        
        if we_have_the_lock:
            
            IN_USE_TEMP_PATHS.add( ( HydrusTime.GetNow(), temp_path ) )
            
        else:
            
            with TEMP_PATH_LOCK:
                
                IN_USE_TEMP_PATHS.add( ( HydrusTime.GetNow(), temp_path ) )
                
            
        
    

def CleanUpOldTempPaths():
    
    with TEMP_PATH_LOCK:
        
        data = list( IN_USE_TEMP_HANDLES_AND_PATHS )
        
        for row in data:
            
            ( time_failed, os_file_handle, temp_path ) = row
            
            if HydrusTime.TimeHasPassed( time_failed + 60 ):
                
                try:
                    
                    os.close( os_file_handle )
                    
                except OSError as e:
                    
                    if HydrusTime.TimeHasPassed( time_failed + 1200 ):
                        
                        HydrusData.Print( f'After multiple attempts, could not close the temporary file {temp_path} ({e}); giving up!' )
                        
                        IN_USE_TEMP_HANDLES_AND_PATHS.discard( row )
                        
                    
                    continue
                    
                
                IN_USE_TEMP_HANDLES_AND_PATHS.discard( row )
                
                CleanUpTempPathDeleteTheClosedPath( temp_path, we_have_the_lock = True )
                
            
        
        data = list( IN_USE_TEMP_PATHS )
        
        for row in data:
            
            ( time_failed, temp_path ) = row
            
            if HydrusTime.TimeHasPassed( time_failed + 60 ):
                
                try:
                    
                    os.remove( temp_path )
                    
                    IN_USE_TEMP_PATHS.discard( row )
                    
                except OSError as e:
                    
                    if HydrusTime.TimeHasPassed( time_failed + 1200 ):
                        
                        HydrusData.Print( f'After multiple attempts, could not delete the temporary file {temp_path} ({e}); giving up!' )
                        
                        IN_USE_TEMP_PATHS.discard( row )
                        
                    
                    continue
                    
                
                IN_USE_TEMP_PATHS.discard( row )
                
            
        
    

def GetCurrentSQLiteTempDir():
    
    if 'SQLITE_TMPDIR' in os.environ:
        
        return os.environ[ 'SQLITE_TMPDIR' ]
        
    
    return GetCurrentTempDir()
    

def GetCurrentTempDir():
    
    return tempfile.gettempdir()
    

def InitialiseHydrusTempDir():
    
    return tempfile.mkdtemp( prefix = 'hydrus' )
    

def SetEnvTempDir( path ):
    
    try:
        
        HydrusPaths.MakeSureDirectoryExists( path )
        
    except Exception as e:
        
        raise Exception( f'Could not create the temp dir "{path}"!' )
        
    
    if not HydrusPaths.DirectoryIsWriteable( path ):
        
        raise Exception( f'The given temp directory, "{path}", does not seem to be writeable-to!' )
        
    
    for tmp_name in ( 'TMPDIR', 'TEMP', 'TMP' ):
        
        if tmp_name in os.environ:
            
            os.environ[ tmp_name ] = path
            
        
    
    tempfile.tempdir = path
    

def GetSubTempDir( prefix = '' ):
    
    hydrus_temp_dir = HG.controller.GetHydrusTempDir()
    
    return tempfile.mkdtemp( prefix = prefix, dir = hydrus_temp_dir )
    

# TODO: Chase up all calls of this and replace with a wrapper object that can do cleaner cleanup and 'when I was spawned' stuff for maintenance
# no more passing around a tuple[ int, str ]
def GetTempPath( prefix: str, suffix = '', dir = None ):
    
    if dir is None:
        
        dir = HG.controller.GetHydrusTempDir()
        
    
    return tempfile.mkstemp( suffix = suffix, prefix = prefix + '_', dir = dir )
    
