import collections.abc
import sqlite3

from hydrus.core import HydrusConstants as HC
from hydrus.core import HydrusLists

from hydrus.client import ClientGlobals as CG
from hydrus.client import ClientServices
from hydrus.client import ClientThreading
from hydrus.client.db import ClientDBModule
from hydrus.client.db import ClientDBServices
from hydrus.client.search import ClientSearchFileSearchContext
from hydrus.client.search import ClientSearchPredicate

# delete this when query_hash_ids changes to an object
def intersection_update_qhi( query_hash_ids: set[ int ] | None, some_hash_ids: collections.abc.Collection[ int ], force_create_new_set = False ) -> set[ int ]:
    
    if query_hash_ids is None:
        
        if not isinstance( some_hash_ids, set ) or force_create_new_set:
            
            some_hash_ids = set( some_hash_ids )
            
        
        return some_hash_ids
        
    else:
        
        query_hash_ids.intersection_update( some_hash_ids )
        
        return query_hash_ids
        
    

class ClientDBFilesQueryRatings( ClientDBModule.ClientDBModule ):
    
    def __init__(
        self,
        cursor: sqlite3.Cursor,
        modules_services: ClientDBServices.ClientDBMasterServices,
    ):
        
        self.modules_services = modules_services
        
        super().__init__( 'client file search using ratings', cursor )
        
    
    def GetHashIdsFromAdvancedRatingPredicate( self, predicate: ClientSearchPredicate.Predicate, query_hash_ids: set[ int ] | None, job_status: ClientThreading.JobStatus | None = None ) -> set[ int ]:
        
        ( logical_operator, service_specifier_primary, service_specifier_secondary, rated ) = predicate.GetValue()
        
        if logical_operator == HC.LOGICAL_OPERATOR_ONLY:
            
            service_keys_primary = service_specifier_primary.GetSpecificKeys()
            
            service_keys_secondary = service_specifier_secondary.GetSpecificKeys().difference( service_keys_primary )
            
            # if rated, we are saying: ALL of PRIMARY have, NONE of remainder SECONDARY have
            # if not rated, we are saying: NONE of PRIMARY have, ALL of remainder SECONDARY have
            
            predicate_primary = ClientSearchPredicate.Predicate(
                ClientSearchPredicate.PREDICATE_TYPE_SYSTEM_RATING_ADVANCED,
                (
                    HC.LOGICAL_OPERATOR_ALL,
                    ClientServices.ServiceSpecifier( service_keys = service_keys_primary ),
                    ClientServices.ServiceSpecifier(),
                    rated
                )
            )
            
            predicate_secondary = ClientSearchPredicate.Predicate(
                ClientSearchPredicate.PREDICATE_TYPE_SYSTEM_RATING_ADVANCED,
                (
                    HC.LOGICAL_OPERATOR_ALL,
                    ClientServices.ServiceSpecifier( service_keys = service_keys_secondary ),
                    ClientServices.ServiceSpecifier(),
                    not rated
                )
            )
            
            # we have to do the 'rated' one first to establish query_hash_ids as a real thing (if it is currently None)
            if rated:
                
                ( first_predicate, second_predicate ) = ( predicate_primary, predicate_secondary )
                
            else:
                
                ( first_predicate, second_predicate ) = ( predicate_secondary, predicate_primary )
                
            
            query_hash_ids = self.GetHashIdsFromAdvancedRatingPredicate( first_predicate, query_hash_ids, job_status = job_status )
            
            if job_status is not None and job_status.IsCancelled():
                
                return set()
                
            
            query_hash_ids = self.GetHashIdsFromAdvancedRatingPredicate( second_predicate, query_hash_ids, job_status = job_status )
            
        else:
            
            if not rated and query_hash_ids is None:
                
                return set()
                
            
            cancelled_hook = None
            
            if job_status is not None:
                
                cancelled_hook = job_status.IsCancelled
                
            
            # could mount the query_hash_ids to a temp table here if we want, but most of the time I think this'll be fast
            
            service_types_to_ids = self.modules_services.GetServiceTypesToServiceIds( service_specifier_primary )
            
            star_service_ids = []
            star_service_ids.extend( service_types_to_ids.get( HC.LOCAL_RATING_LIKE, [] ) )
            star_service_ids.extend( service_types_to_ids.get( HC.LOCAL_RATING_NUMERICAL, [] ) )
            
            incdec_service_ids = service_types_to_ids.get( HC.LOCAL_RATING_INCDEC, [] )
            
            if logical_operator == HC.LOGICAL_OPERATOR_ANY:
                
                if rated:
                    
                    # the files that are rated anywhere, simple union
                    
                    result_hash_ids = set()
                    
                    if len( star_service_ids ) > 0:
                        
                        query = f'SELECT DISTINCT hash_id FROM local_ratings WHERE service_id IN {HydrusLists.SplayListForDB( star_service_ids )};'
                        
                        result_hash_ids.update( self._STI( self._ExecuteCancellable( query, (), cancelled_hook ) ) )
                        
                    
                    if len( incdec_service_ids ) > 0:
                        
                        query = f'SELECT DISTINCT hash_id FROM local_incdec_ratings WHERE service_id IN {HydrusLists.SplayListForDB( incdec_service_ids )} AND rating > 0;'
                        
                        result_hash_ids.update( self._STI( self._ExecuteCancellable( query, (), cancelled_hook ) ) )
                        
                    
                    query_hash_ids = intersection_update_qhi( query_hash_ids, result_hash_ids )
                    
                else:
                    
                    # the files that are not-rated anywhere, aka anything not rated everywhere
                    
                    predicate_exclusive = ClientSearchPredicate.Predicate(
                        ClientSearchPredicate.PREDICATE_TYPE_SYSTEM_RATING_ADVANCED,
                        (
                            HC.LOGICAL_OPERATOR_ALL,
                            service_specifier_primary,
                            service_specifier_secondary,
                            True
                        )
                    )
                    
                    undesired_hash_ids = self.GetHashIdsFromAdvancedRatingPredicate( predicate_exclusive, set( query_hash_ids ), job_status = job_status )
                    
                    query_hash_ids.difference_update( undesired_hash_ids )
                    
                
            elif logical_operator == HC.LOGICAL_OPERATOR_ALL:
                
                if rated:
                    
                    # the files are rated everywhere, simple intersection
                    
                    result_hash_ids = None
                    
                    for service_id in star_service_ids:
                        
                        query = 'SELECT hash_id FROM local_ratings WHERE service_id = ?;'
                        
                        this_service_hash_ids = self._STS( self._ExecuteCancellable( query, ( service_id, ), cancelled_hook ) )
                        
                        if result_hash_ids is None:
                            
                            result_hash_ids = this_service_hash_ids
                            
                        else:
                            
                            result_hash_ids.intersection_update( this_service_hash_ids )
                            
                        
                    
                    for service_id in incdec_service_ids:
                        
                        query = 'SELECT hash_id FROM local_incdec_ratings WHERE service_id = ? AND rating > 0;'
                        
                        this_service_hash_ids = self._STS( self._ExecuteCancellable( query, ( service_id, ), cancelled_hook ) )
                        
                        if result_hash_ids is None:
                            
                            result_hash_ids = this_service_hash_ids
                            
                        else:
                            
                            result_hash_ids.intersection_update( this_service_hash_ids )
                            
                        
                    
                    if result_hash_ids is None:
                        
                        result_hash_ids = set()
                        
                    
                    query_hash_ids = intersection_update_qhi( query_hash_ids, result_hash_ids )
                    
                else:
                    
                    # the files are not-rated everywhere, i.e. anything not rated anywhere
                    
                    predicate_exclusive = ClientSearchPredicate.Predicate(
                        ClientSearchPredicate.PREDICATE_TYPE_SYSTEM_RATING_ADVANCED,
                        (
                            HC.LOGICAL_OPERATOR_ANY,
                            service_specifier_primary,
                            service_specifier_secondary,
                            True
                        )
                    )
                    
                    undesired_hash_ids = self.GetHashIdsFromAdvancedRatingPredicate( predicate_exclusive, set( query_hash_ids ), job_status = job_status )
                    
                    query_hash_ids.difference_update( undesired_hash_ids )
                    
                
            
        
        return query_hash_ids
        
    
    def GetHashIdsFromAdvancedRatingPredicateExclusiveOnly( self, predicate: ClientSearchPredicate.Predicate, query_hash_ids: set[ int ], job_status: ClientThreading.JobStatus | None = None ) -> set[ int ]:
        
        ( logical_operator, service_specifier_primary, service_specifier_secondary, rated ) = predicate.GetValue()
        
        if not rated and logical_operator != HC.LOGICAL_OPERATOR_ONLY:
            
            query_hash_ids = self.GetHashIdsFromAdvancedRatingPredicate( predicate, query_hash_ids, job_status = job_status )
            
        
        return query_hash_ids
        
    
    def GetHashIdsFromAdvancedRatingPredicateInclusiveOnly( self, predicate: ClientSearchPredicate.Predicate, query_hash_ids: set[ int ] | None, job_status: ClientThreading.JobStatus | None = None ) -> set[ int ] | None:
        
        ( logical_operator, service_specifier_primary, service_specifier_secondary, rated ) = predicate.GetValue()
        
        if rated or logical_operator == HC.LOGICAL_OPERATOR_ONLY:
            
            query_hash_ids = self.GetHashIdsFromAdvancedRatingPredicate( predicate, query_hash_ids, job_status = job_status )
            
        
        return query_hash_ids
        
    
    def GetHashIdsFromSimpleRatingPredicates( self, file_search_context: ClientSearchFileSearchContext.FileSearchContext, query_hash_ids: set[ int ] | None, job_status: ClientThreading.JobStatus | None = None ) -> set[ int ] | None:
        
        cancelled_hook = None
        
        if job_status is not None:
            
            cancelled_hook = job_status.IsCancelled
            
        
        system_predicates = file_search_context.GetSystemPredicates()
        
        for ( operator, value, rating_service_key ) in system_predicates.GetRatingsPredicates():
            
            service_id = self.modules_services.GetServiceId( rating_service_key )
            
            if value == 'not rated':
                
                continue
                
            
            if value == 'rated':
                
                rating_hash_ids = self._STI( self._ExecuteCancellable( 'SELECT hash_id FROM local_ratings WHERE service_id = ?;', ( service_id, ), cancelled_hook ) )
                
                query_hash_ids = intersection_update_qhi( query_hash_ids, rating_hash_ids )
                
            else:
                
                service = CG.client_controller.services_manager.GetService( rating_service_key )
                
                service_type = service.GetServiceType()
                
                if service_type in HC.STAR_RATINGS_SERVICES:
                    
                    if service.GetServiceType() == HC.LOCAL_RATING_LIKE:
                        
                        half_a_star_value = 0.5
                        
                    else:
                        
                        one_star_value = service.GetOneStarValue()
                        
                        half_a_star_value = one_star_value / 2
                        
                    
                    if isinstance( value, str ):
                        
                        value = float( value )
                        
                    
                    # floats are a pain! as is storing rating as 0.0-1.0 and then allowing number of stars to change!
                    
                    if operator == HC.UNICODE_APPROX_EQUAL:
                        
                        predicate = str( ( value - half_a_star_value ) * 0.8 ) + ' < rating AND rating < ' + str( ( value + half_a_star_value ) * 1.2 )
                        
                    elif operator == '<':
                        
                        predicate = 'rating <= ' + str( value - half_a_star_value )
                        
                    elif operator == '>':
                        
                        predicate = 'rating > ' + str( value + half_a_star_value )
                        
                    elif operator == '=':
                        
                        predicate = str( value - half_a_star_value ) + ' < rating AND rating <= ' + str( value + half_a_star_value )
                        
                    else:
                        
                        continue
                        
                    
                    query = f'SELECT hash_id FROM local_ratings WHERE service_id = ? AND {predicate};'
                    
                    rating_hash_ids = self._STI( self._ExecuteCancellable( query, ( service_id, ), cancelled_hook ) )
                    
                    query_hash_ids = intersection_update_qhi( query_hash_ids, rating_hash_ids )
                    
                elif service_type == HC.LOCAL_RATING_INCDEC:
                    
                    if operator == '<' or ( operator == '=' and value == 0 ):
                        
                        continue
                        
                    else:
                        
                        if operator == HC.UNICODE_APPROX_EQUAL:
                            
                            min_value = max( value - 1, int( value * 0.8 ) )
                            max_value = min( value + 1, int( value * 1.2 ) )
                            
                            predicate = '{} < rating AND rating < {}'.format( min_value, max_value )
                            
                        else:
                            
                            predicate = 'rating {} {}'.format( operator, value )
                            
                        
                        query = f'SELECT hash_id FROM local_incdec_ratings WHERE service_id = ? AND {predicate};'
                        
                        rating_hash_ids = self._STI( self._ExecuteCancellable( query, ( service_id, ), cancelled_hook ) )
                        
                        query_hash_ids = intersection_update_qhi( query_hash_ids, rating_hash_ids )
                        
                    
                
            
        
        return query_hash_ids
        
    
    def GetTablesAndColumnsThatUseDefinitions( self, content_type: int ) -> list[ tuple[ str, str ] ]:
        
        tables_and_columns = []
        
        return tables_and_columns
        
    
