import collections.abc
import threading

from qtpy import QtCore as QC
from qtpy import QtWidgets as QW

from hydrus.core import HydrusConstants as HC
from hydrus.core import HydrusData
from hydrus.core import HydrusExceptions
from hydrus.core import HydrusLists
from hydrus.core import HydrusNumbers
from hydrus.core import HydrusSerialisable
from hydrus.core import HydrusTags
from hydrus.core import HydrusTime

from hydrus.client import ClientApplicationCommand as CAC
from hydrus.client import ClientConstants as CC
from hydrus.client import ClientGlobals as CG
from hydrus.client import ClientThreading
from hydrus.client.executables import ClientExecutableActions
from hydrus.client.gui import ClientGUIAsync
from hydrus.client.gui import ClientGUICore as CGC
from hydrus.client.gui import ClientGUIDialogsMessage
from hydrus.client.gui import ClientGUIDialogsQuick
from hydrus.client.gui import ClientGUIFunctions
from hydrus.client.gui import ClientGUIMenus
from hydrus.client.gui import QtPorting as QP
from hydrus.client.gui.executables import ClientGUIExecutableActions
from hydrus.client.gui.lists import ClientGUIListBoxes
from hydrus.client.gui.lists import ClientGUIListBoxesData
from hydrus.client.gui.parsing import ClientGUIParsingLegacy
from hydrus.client.gui.search import ClientGUISearch
from hydrus.client.gui.widgets import ClientGUICommon
from hydrus.client.gui.widgets import ClientGUIMenuButton
from hydrus.client.media import ClientMedia
from hydrus.client.metadata import ClientTags
from hydrus.client.metadata import ClientTagSorting
from hydrus.client.parsing import ClientParsingLegacy
from hydrus.client.parsing import ClientParsingResults
from hydrus.client.search import ClientSearchPredicate
from hydrus.client.search import ClientSearchTagContext

def FilterSuggestedPredicatesForMedia( predicates: collections.abc.Sequence[ ClientSearchPredicate.Predicate ], medias: collections.abc.Collection[ ClientMedia.Media ], service_key: bytes ) -> list[ ClientSearchPredicate.Predicate ]:
    
    # step one: check for ideal tags and parents! don't suggest something that already exists by other means
    
    predicates_to_tag_implications = { predicate : predicate.GetKnownTagImplications() for predicate in predicates }
    
    tags_to_look_at = HydrusLists.MassUnion( predicates_to_tag_implications.values() )
    
    useful_tags = FilterSuggestedTagsForMedia( ClientTags.TAG_DISPLAY_DISPLAY_ACTUAL, tags_to_look_at, medias, service_key )
    
    filtered_predicates = [ predicate for ( predicate, tag_implications ) in predicates_to_tag_implications.items() if not tag_implications.isdisjoint( useful_tags ) ]
    
    # step two: check for storage tags, since the fundamental tag filtering guy will not be aware of ideal/parent tags on a recently-pended tag
    # TODO: you can remove this when we have a Tag object that knows this stuff and tag managers will be able to answer fully
    
    predicates_to_storage_tags = { predicate : predicate.GetValue() for predicate in filtered_predicates }
    
    tags_to_look_at = set( predicates_to_storage_tags.values() )
    
    useful_tags = FilterSuggestedTagsForMedia( ClientTags.TAG_DISPLAY_STORAGE, tags_to_look_at, medias, service_key )
    
    filtered_predicates = [ predicate for ( predicate, storage_tag ) in predicates_to_storage_tags.items() if storage_tag in useful_tags ]
    
    return filtered_predicates
    

def FilterSuggestedTagsForMedia( tag_display_type: int, tags: collections.abc.Sequence[ str ], medias: collections.abc.Collection[ ClientMedia.Media ], service_key: bytes ) -> list[ str ]:
    
    num_media = len( medias )
    
    useful_tags_set = set( tags )
    
    ( current_tags_to_count, deleted_tags_to_count, pending_tags_to_count, petitioned_tags_to_count ) = ClientMedia.GetMediasTagCount( medias, service_key, tag_display_type )
    
    current_tags_to_count.update( pending_tags_to_count )
    
    # TODO: figure out a nicer way to filter out siblings and parents here
    # I moved it forward with the updated filtersuggestedpredicates above, but we aren't there yet since the GetMediasTagCount does not know ideals until a full content update goes through with the calcs
    # getting there though; once we can do the calc in a tag object itself since we know ideals in each manager, I think we'll know everything
    # maybe have to wait for when tags always know their siblings
    # then we could also filter out worse/better siblings of the same count
    
    for ( tag, count ) in current_tags_to_count.items():
        
        if count == num_media:
            
            useful_tags_set.discard( tag )
            
        
    
    tags_filtered = [ tag for tag in tags if tag in useful_tags_set ]
    
    return tags_filtered
    

class ListBoxTagsSuggestionsFavourites( ClientGUIListBoxes.ListBoxTagsStrings ):
    
    def __init__( self, parent, service_key, activate_callable, sort_tags = True ):
        
        super().__init__( parent, service_key = service_key, sort_tags = sort_tags, tag_display_type = ClientTags.TAG_DISPLAY_STORAGE )
        
        self._activate_callable = activate_callable
        
        width = CG.client_controller.new_options.GetInteger( 'suggested_tags_width' )
        
        if width is not None:
            
            self.setMinimumWidth( width )
            
        
    
    def _Activate( self, ctrl_down, shift_down ) -> bool:
        
        if len( self._selected_terms ) > 0:
            
            tags = set( self._GetTagsFromTerms( self._selected_terms ) )
            
            self._activate_callable( tags )
            
            self._RemoveSelectedTerms()
            
            self._DataHasChanged()
            
            return True
            
        
        return False
        
    
    def _InitialiseTagDecoration( self ):
        
        self._show_parent_decorators = CG.client_controller.new_options.GetBoolean( 'show_parent_decorators_on_suggestion_taglists' )
        self._show_sibling_decorators = CG.client_controller.new_options.GetBoolean( 'show_sibling_decorators_on_suggestion_taglists' )
        
        self._extra_parent_rows_allowed = CG.client_controller.new_options.GetBoolean( 'expand_parents_on_suggestion_taglists' )
        
    
    def _Sort( self ):
        
        self._RegenTermsToIndices()
        
    
    def ActivateAll( self ):
        
        self._activate_callable( self.GetTags() )
        
    
    def TakeFocusForUser( self ):
        
        self.SelectTopItem()
        
        self.setFocus( QC.Qt.FocusReason.OtherFocusReason )
        
    

class ListBoxTagsSuggestionsRelated( ClientGUIListBoxes.ListBoxTagsPredicates ):
    
    def __init__( self, parent, service_key, activate_callable ):
        
        super().__init__( parent, tag_display_type = ClientTags.TAG_DISPLAY_STORAGE )
        
        self._activate_callable = activate_callable
        
        width = CG.client_controller.new_options.GetInteger( 'suggested_tags_width' )
        
        self.setMinimumWidth( width )
        
    
    def _Activate( self, ctrl_down, shift_down ) -> bool:
        
        if len( self._selected_terms ) > 0:
            
            tags = set( self._GetTagsFromTerms( self._selected_terms ) )
            
            self._activate_callable( tags )
            
            self._RemoveSelectedTerms()
            
            self._DataHasChanged()
            
            return True
            
        
        return False
        
    
    def _GenerateTermFromPredicate( self, predicate: ClientSearchPredicate.Predicate ) -> ClientGUIListBoxesData.ListBoxItemPredicate:
        
        predicate = predicate.GetCountlessCopy()
        
        return ClientGUIListBoxesData.ListBoxItemPredicate( predicate )
        
    
    def _InitialiseTagDecoration( self ):
        
        self._show_parent_decorators = CG.client_controller.new_options.GetBoolean( 'show_parent_decorators_on_suggestion_taglists' )
        self._show_sibling_decorators = CG.client_controller.new_options.GetBoolean( 'show_sibling_decorators_on_suggestion_taglists' )
        
        self._extra_parent_rows_allowed = CG.client_controller.new_options.GetBoolean( 'expand_parents_on_suggestion_taglists' )
        
    
    def _Sort( self ):
        
        self._RegenTermsToIndices()
        
    
    def TakeFocusForUser( self ):
        
        self.SelectTopItem()
        
        self.setFocus( QC.Qt.FocusReason.OtherFocusReason )
        
    

class MostUsedTagsPanel( QW.QWidget ):
    
    mouseActivationOccurred = QC.Signal()
    
    def __init__( self, parent, service_key, tag_presentation_location: int, activate_callable ):
        
        super().__init__( parent )
        
        self._service_key = service_key
        self._tag_presentation_location = tag_presentation_location
        self._media = []
        
        vbox = QP.VBoxLayout()
        
        self._favourite_tags = ListBoxTagsSuggestionsFavourites( self, self._service_key, activate_callable, sort_tags = False )
        
        QP.AddToLayout( vbox, self._favourite_tags, CC.FLAGS_EXPAND_BOTH_WAYS )
        
        self.setLayout( vbox )
        
        self._UpdateTagDisplay()
        
        self._favourite_tags.mouseActivationOccurred.connect( self.mouseActivationOccurred )
        
        CG.client_controller.sub( self, 'NotifyNewMostUsedTags', 'notify_new_most_used_tags' )
        
    
    def _UpdateTagDisplay( self ):
        
        favourites = list( CG.client_controller.new_options.GetSuggestedTagsMostUsed( self._service_key ) )
        
        ClientTagSorting.SortTags( CG.client_controller.new_options.GetDefaultTagSort( self._tag_presentation_location ), favourites )
        
        tags = FilterSuggestedTagsForMedia( ClientTags.TAG_DISPLAY_STORAGE, favourites, self._media, self._service_key )
        
        self._favourite_tags.SetTags( tags )
        
    
    def MediaUpdated( self ):
        
        self._UpdateTagDisplay()
        
    
    def NotifyNewMostUsedTags( self ):
        
        self._UpdateTagDisplay()
        
    
    def SetMedia( self, media ):
        
        self._media = media
        
        self._UpdateTagDisplay()
        
    
    def TakeFocusForUser( self ):
        
        self._favourite_tags.TakeFocusForUser()
        
    

class RecentTagsPanel( QW.QWidget ):
    
    mouseActivationOccurred = QC.Signal()
    
    def __init__( self, parent, service_key, activate_callable ):
        
        super().__init__( parent )
        
        self._service_key = service_key
        self._media = []
        
        self._last_fetched_tags = []
        
        self._new_options = CG.client_controller.new_options
        
        vbox = QP.VBoxLayout()
        
        clear_button = QW.QPushButton( 'clear', self )
        clear_button.clicked.connect( self.EventClear )
        
        self._recent_tags = ListBoxTagsSuggestionsFavourites( self, self._service_key, activate_callable, sort_tags = False )
        
        QP.AddToLayout( vbox, clear_button, CC.FLAGS_EXPAND_PERPENDICULAR )
        QP.AddToLayout( vbox, self._recent_tags, CC.FLAGS_EXPAND_BOTH_WAYS )
        
        self.setLayout( vbox )
        
        self._RefreshRecentTags()
        
        self._recent_tags.mouseActivationOccurred.connect( self.mouseActivationOccurred )
        
    
    def _RefreshRecentTags( self ):
        
        def qt_code( recent_tags ):
            
            self._last_fetched_tags = recent_tags
            
            self._UpdateTagDisplay()
            
            if len( self._recent_tags.GetTags() ) > 0:
                
                self._recent_tags.SelectTopItem()
                
            
        
        def do_it( service_key ):
            
            recent_tags = CG.client_controller.Read( 'recent_tags', service_key )
            
            CG.client_controller.CallAfterQtSafe( self, qt_code, recent_tags )
            
        
        CG.client_controller.CallToThread( do_it, self._service_key )
        
    
    def _UpdateTagDisplay( self ):
        
        tags = FilterSuggestedTagsForMedia( ClientTags.TAG_DISPLAY_STORAGE, self._last_fetched_tags, self._media, self._service_key )
        
        self._recent_tags.SetTags( tags )
        
    
    def EventClear( self ):
        
        from hydrus.client.gui import ClientGUIDialogsQuick
        
        result = ClientGUIDialogsQuick.GetYesNo( self, 'Clear recent tags?' )
        
        if result == QW.QDialog.DialogCode.Accepted:
            
            CG.client_controller.Write( 'push_recent_tags', self._service_key, None )
            
            self._last_fetched_tags = []
            
            self._UpdateTagDisplay()
            
        
    
    def RefreshRecentTags( self ):
        
        self._RefreshRecentTags()
        
    
    def MediaUpdated( self ):
        
        self._UpdateTagDisplay()
        
    
    def SetMedia( self, media ):
        
        self._media = media
        
        self._UpdateTagDisplay()
        
        self._RefreshRecentTags()
        
    
    def TakeFocusForUser( self ):
        
        self._recent_tags.TakeFocusForUser()
        
    

class RelatedTagsPanel( QW.QWidget ):
    
    mouseActivationOccurred = QC.Signal()
    
    def __init__( self, parent, service_key, activate_callable ):
        
        super().__init__( parent )
        
        self._service_key = service_key
        self._media = []
        
        self._last_fetched_predicates = []
        
        self._have_done_search_with_this_search_context = False
        self._last_max_time_to_take = None
        
        self._selected_tags = set()
        
        self._new_options = CG.client_controller.new_options
        
        vbox = QP.VBoxLayout()
        
        self._status_label = ClientGUICommon.BetterStaticText( self, label = 'ready' )
        
        tag_context = ClientSearchTagContext.TagContext( service_key = self._service_key, display_service_key = self._service_key )
        
        self._tag_context_button = ClientGUISearch.TagContextButton( self, tag_context, combined_tags_ok = False )
        
        start_on = CG.client_controller.new_options.GetBoolean( 'tag_suggestions_related_tags_just_do_local_files_default' )
        
        self._just_do_local_files = ClientGUICommon.OnOffButton( self, on_label = 'just for my files', off_label = 'for all known files', start_on = start_on )
        self._just_do_local_files.setToolTip( ClientGUIFunctions.WrapToolTip( 'Select how big the search is. Searching across all known files on a repository produces high quality results but takes a long time.' ) )
        
        start_on = CG.client_controller.new_options.GetBoolean( 'tag_suggestions_related_tags_search_siblings_and_parents_default' )
        
        self._tag_display_type = ClientGUICommon.OnOffButton( self, on_label = 'searching through siblings and parents', off_label = 'not searching siblings and parents', start_on = start_on )
        
        tt = 'Select whether to search through the "display" tag store, which is connected and merged by sibling and parent data, or the "storage" store, which just has the raw mappings as they are edited.'
        tt += '\n\n'
        tt += 'NOTE: The namespace weighting/filtering still applies to tags in their ideal, sibling form. If you want to de-weight all "series" tags, then searching for "my cool series" when a "my cool series->series:my cool series" sibling relationship exists will cause that tag to not be searched, since it ultimately _is_ a "series" tag. Same deal for suggested results: they are weighed on how they will ideally appear in the end, not what they actually are.'
        tt += '\n\n'
        tt += 'This widget will not suggest any tags that sibling to anything that anything that already exists will sibling to, either. Nor will it suggest a parent that is already implied. Every suggestion this list offers should make an actual change to what you see when the dialog oks.'
        
        self._tag_display_type.setToolTip( ClientGUIFunctions.WrapToolTip( tt ) )
        
        tt = 'If you select some tags, this will search using only those as reference!'
        
        self._button_1 = QW.QPushButton( 'quick', self )
        self._button_1.clicked.connect( self.RefreshQuick )
        self._button_1.setMinimumWidth( 30 )
        self._button_1.setToolTip( ClientGUIFunctions.WrapToolTip( tt ) )
        
        self._button_2 = QW.QPushButton( 'medium', self )
        self._button_2.clicked.connect( self.RefreshMedium )
        self._button_2.setMinimumWidth( 30 )
        self._button_2.setToolTip( ClientGUIFunctions.WrapToolTip( tt ) )
        
        self._button_3 = QW.QPushButton( 'thorough', self )
        self._button_3.clicked.connect( self.RefreshThorough )
        self._button_3.setMinimumWidth( 30 )
        self._button_3.setToolTip( ClientGUIFunctions.WrapToolTip( tt ) )
        
        menu_template_items = []
        
        check_manager = ClientGUICommon.CheckboxManagerOptions( 'tag_suggestions_related_tags_just_do_local_files_default' )
        
        menu_template_items.append( ClientGUIMenuButton.MenuTemplateItemCheck( 'always start with "just for my files"', 'Select whether to boot this dialog searching just amongst your local files or all known files.', check_manager ) )
        
        check_manager = ClientGUICommon.CheckboxManagerOptions( 'tag_suggestions_related_tags_search_siblings_and_parents_default' )
        
        menu_template_items.append( ClientGUIMenuButton.MenuTemplateItemCheck( 'always start with "searching through siblings and parents"', 'Select whether to boot this dialog searching siblings and parents or just "storage" tags.', check_manager ) )
        
        self._cog_button = ClientGUIMenuButton.CogIconButton( self, menu_template_items )
        
        self._related_tags = ListBoxTagsSuggestionsFavourites( self, self._service_key, activate_callable, sort_tags = False )
        
        button_hbox = QP.HBoxLayout()
        
        QP.AddToLayout( button_hbox, self._button_1, CC.FLAGS_EXPAND_SIZER_BOTH_WAYS )
        QP.AddToLayout( button_hbox, self._button_2, CC.FLAGS_EXPAND_SIZER_BOTH_WAYS )
        QP.AddToLayout( button_hbox, self._button_3, CC.FLAGS_EXPAND_SIZER_BOTH_WAYS )
        QP.AddToLayout( button_hbox, self._cog_button, CC.FLAGS_CENTER_PERPENDICULAR )
        
        QP.AddToLayout( vbox, self._status_label, CC.FLAGS_EXPAND_PERPENDICULAR )
        QP.AddToLayout( vbox, self._tag_context_button, CC.FLAGS_EXPAND_PERPENDICULAR )
        QP.AddToLayout( vbox, self._just_do_local_files, CC.FLAGS_EXPAND_PERPENDICULAR )
        QP.AddToLayout( vbox, self._tag_display_type, CC.FLAGS_EXPAND_PERPENDICULAR )
        QP.AddToLayout( vbox, button_hbox, CC.FLAGS_EXPAND_PERPENDICULAR )
        QP.AddToLayout( vbox, self._related_tags, CC.FLAGS_EXPAND_BOTH_WAYS )
        
        self.setLayout( vbox )
        
        self._related_tags.mouseActivationOccurred.connect( self.mouseActivationOccurred )
        
        self._tag_context_button.valueChanged.connect( self._NotifyChangesToSearchContext )
        self._just_do_local_files.valueChanged.connect( self._NotifyChangesToSearchContext )
        self._tag_display_type.valueChanged.connect( self._NotifyChangesToSearchContext )
        
    
    def _FetchRelatedTags( self, max_time_to_take ):
        
        def do_it( file_service_key, tag_service_key, tag_display_type, search_tags ):
            
            def qt_code( predicates, num_done, num_to_do, num_skipped, total_time_took ):
                
                if num_skipped == 0:
                    
                    tags_s = 'tags'
                    
                else:
                    
                    tags_s = 'tags ({} skipped)'.format( HydrusNumbers.ToHumanInt( num_skipped ) )
                    
                
                if num_done == num_to_do:
                    
                    num_done_s = 'Searched {} {} in '.format( HydrusNumbers.ToHumanInt( num_done ), tags_s )
                    
                else:
                    
                    num_done_s = '{} {} searched fully in '.format( HydrusNumbers.ValueRangeToPrettyString( num_done, num_to_do ), tags_s )
                    
                
                label = '{}{}.'.format( num_done_s, HydrusTime.TimeDeltaToPrettyTimeDelta( total_time_took ) )
                
                self._status_label.setText( label )
                
                self._last_fetched_predicates = predicates
                
                self._UpdateTagDisplay()
                
                self._have_done_search_with_this_search_context = True
                
            
            start_time = HydrusTime.GetNowPrecise()
            
            concurrence_threshold = CG.client_controller.new_options.GetInteger( 'related_tags_concurrence_threshold_percent' ) / 100
            search_tag_slices_weight_dict = { ':' : 1.0, '' : 1.0 }
            result_tag_slices_weight_dict = { ':' : 1.0, '' : 1.0 }
            
            ( related_tags_search_tag_slices_weight_percent, related_tags_result_tag_slices_weight_percent ) = CG.client_controller.new_options.GetRelatedTagsTagSliceWeights()
            
            for ( tag_slice, weight_percent ) in related_tags_search_tag_slices_weight_percent:
                
                if HydrusTags.IsNamespaceTagSlice( tag_slice ):
                    
                    tag_slice = tag_slice[ : -1 ]
                    
                
                search_tag_slices_weight_dict[ tag_slice ] = weight_percent / 100
                
            
            for ( tag_slice, weight_percent ) in related_tags_result_tag_slices_weight_percent:
                
                if HydrusTags.IsNamespaceTagSlice( tag_slice ):
                    
                    tag_slice = tag_slice[ : -1 ]
                    
                
                result_tag_slices_weight_dict[ tag_slice ] = weight_percent / 100
                
            
            tag_context = self._tag_context_button.GetValue()
            
            ( num_done, num_to_do, num_skipped, predicates ) = CG.client_controller.Read(
                'related_tags',
                file_service_key,
                tag_context,
                search_tags,
                tag_display_type = tag_display_type,
                max_time_to_take = max_time_to_take,
                concurrence_threshold = concurrence_threshold,
                search_tag_slices_weight_dict = search_tag_slices_weight_dict,
                result_tag_slices_weight_dict = result_tag_slices_weight_dict
            )
            
            total_time_took = HydrusTime.GetNowPrecise() - start_time
            
            predicates = ClientSearchPredicate.SortPredicates( predicates )
            
            CG.client_controller.CallAfterQtSafe( self, qt_code, predicates, num_done, num_to_do, num_skipped, total_time_took )
            
        
        self._last_max_time_to_take = max_time_to_take
        
        self._related_tags.SetTags( [] )
        
        if len( self._selected_tags ) == 0:
            
            search_tags = ClientMedia.GetMediasTags( self._media, self._service_key, ClientTags.TAG_DISPLAY_STORAGE, ( HC.CONTENT_STATUS_CURRENT, HC.CONTENT_STATUS_PENDING ) )
            
        else:
            
            search_tags = self._selected_tags
            
        
        if len( search_tags ) == 0:
            
            self._status_label.setVisible( False )
            
            return
            
        
        self._status_label.setVisible( True )
        
        self._status_label.setText( 'searching' + HC.UNICODE_ELLIPSIS )
        
        if self._just_do_local_files.IsOn():
            
            file_service_key = CC.COMBINED_LOCAL_FILE_DOMAINS_SERVICE_KEY
            
        else:
            
            file_service_key = CC.COMBINED_FILE_SERVICE_KEY
            
        
        tag_service_key = self._service_key
        
        if self._tag_display_type.IsOn():
            
            tag_display_type = ClientTags.TAG_DISPLAY_DISPLAY_ACTUAL
            
        else:
            
            tag_display_type = ClientTags.TAG_DISPLAY_STORAGE
            
        
        CG.client_controller.CallToThread( do_it, file_service_key, tag_service_key, tag_display_type, search_tags )
        
    
    def _NotifyChangesToSearchContext( self ):
        
        self._have_done_search_with_this_search_context = False
        
        if self.isVisible():
            
            self._RepeatLastSearch()
            
        
    
    def _RepeatLastSearch( self ):
        
        if self._last_max_time_to_take is None:
            
            self.RefreshQuick()
            
        else:
            
            self._FetchRelatedTags( self._last_max_time_to_take )
            
        
    
    def _UpdateTagDisplay( self ):
        
        #tags = [ predicate.GetValue() for predicate in self._last_fetched_predicates ]
        
        #filtered_tags = FilterSuggestedTagsForMedia( ClientTags.TAG_DISPLAY_STORAGE, tags, self._media, self._service_key )
        filtered_predicates = FilterSuggestedPredicatesForMedia( self._last_fetched_predicates, self._media, self._service_key )
        
        filtered_tags = [ predicate.GetValue() for predicate in filtered_predicates ]
        
        self._related_tags.SetTags( filtered_tags )
        
    
    def RefreshQuick( self ):
        
        max_time_to_take = HydrusTime.SecondiseMSFloat( self._new_options.GetInteger( 'related_tags_search_1_duration_ms' ) )
        
        self._FetchRelatedTags( max_time_to_take )
        
    
    def RefreshMedium( self ):
        
        max_time_to_take = HydrusTime.SecondiseMSFloat( self._new_options.GetInteger( 'related_tags_search_2_duration_ms' ) )
        
        self._FetchRelatedTags( max_time_to_take )
        
    
    def RefreshThorough( self ):
        
        max_time_to_take = HydrusTime.SecondiseMSFloat( self._new_options.GetInteger( 'related_tags_search_3_duration_ms' ) )
        
        self._FetchRelatedTags( max_time_to_take )
        
    
    def MediaUpdated( self ):
        
        self._UpdateTagDisplay()
        
    
    def NotifyUserLooking( self ):
        
        if not self._have_done_search_with_this_search_context:
            
            # if we schedule this in _this_ qt event, it tends to crowd out stuff like dialog init. so let's give at least on frame of break
            CG.client_controller.CallAfterQtSafe( self, self._RepeatLastSearch )
            
        
    
    def SetMedia( self, media ):
        
        self._media = media
        
        self._status_label.setText( 'ready' )
        
        self._related_tags.SetTags( [] )
        
        self._NotifyChangesToSearchContext()
        
    
    def SetSelectedTags( self, tags ):
        
        self._selected_tags = tags
        
    
    def TakeFocusForUser( self ):
        
        self._related_tags.TakeFocusForUser()
        
    

class ExternalLookupStatusWidget( ClientGUICommon.StaticBox ):
    
    def __init__( self, parent ):
        
        super().__init__( parent, 'call status' )
        
        self._job_status: ClientThreading.JobStatus | None = None
        self._parsed_posts: list[ ClientParsingResults.ParsedPost ] = []
        self._menu_template_items: list[ ClientGUIMenuButton.MenuTemplateItem ] = []
        
        self._lock = threading.Lock()
        
        self._recent_urls = []
        
        self._status = ClientGUICommon.BetterStaticText( self )
        
        self._status.setWordWrap( True )
        
        self._metadata_button = ClientGUICommon.IconButton( self, CC.global_icons().link, self._ShowMetadataMenu )
        self._metadata_button.setToolTip( ClientGUIFunctions.WrapToolTip( 'urls and other metadata found by the script' ) )
        
        self._cancel_button = ClientGUICommon.IconButton( self, CC.global_icons().stop, self.CancelButton )
        
        #
        
        hbox = QP.HBoxLayout()
        
        QP.AddToLayout( hbox, self._metadata_button, CC.FLAGS_CENTER_PERPENDICULAR )
        QP.AddToLayout( hbox, self._cancel_button, CC.FLAGS_CENTER_PERPENDICULAR )
        
        self.Add( self._status, CC.FLAGS_EXPAND_PERPENDICULAR )
        self.Add( hbox, CC.FLAGS_ON_RIGHT )
        
        #
        
        self._Reset()
        
    
    def _ShowMetadataMenu( self ):
        
        with self._lock:
            
            menu = ClientGUIMenus.GenerateMenu( self )
            
            ClientGUIMenuButton.PopulateMenuFromTemplateItems( menu, self._menu_template_items )
            
        
        CGC.core().PopupMenu( self, menu )
        
    
    def _Reset( self ):
        
        self._status.clear()
        
        self._metadata_button.setEnabled( False )
        self._cancel_button.setEnabled( False )
        
    
    def _Update( self ):
        
        if self._job_status is None:
            
            self._Reset()
            
        else:
            
            text = self._job_status.GetStatusText()
            
            if text is None:
                
                text = ''
                
            
            self._status.setText( text )
            
            job_is_done = self._job_status.IsDone()
            
            self._cancel_button.setEnabled( not job_is_done )
            
        
    
    def TIMERUIUpdate( self ):
        
        with self._lock:
            
            self._Update()
            
            if self._job_status is None:
                
                CG.client_controller.gui.UnregisterUIUpdateWindow( self )
                
            
        
    
    def CancelButton( self ):
        
        with self._lock:
            
            if self._job_status is not None:
                
                self._job_status.Cancel()
                
            
        
    
    def SetParsedPosts( self, parsed_posts: list[ ClientParsingResults.ParsedPost ] ):
        
        with self._lock:
            
            self._parsed_posts = parsed_posts
            
            self._menu_template_items = []
            
            #
            
            desired_urls = HydrusLists.MassExtend( ( parsed_post.GetURLs( ( HC.URL_TYPE_DESIRED, ) ) for parsed_post in self._parsed_posts ) )
            source_urls = HydrusLists.MassExtend( ( parsed_post.GetURLs( ( HC.URL_TYPE_SOURCE, ) ) for parsed_post in self._parsed_posts ) )
            
            if len( desired_urls ) + len( source_urls ) > 0:
                
                for ( job_urls, menu_name ) in (
                    ( desired_urls, 'primary urls' ),
                    ( source_urls, 'source urls' )
                ):
                    
                    if len( job_urls ) > 0:
                        
                        open_submenu_template_items = []
                        copy_submenu_template_items = []
                        download_submenu_template_items = []
                        
                        for url in job_urls:
                            
                            open_submenu_template_items.append(
                                ClientGUIMenuButton.MenuTemplateItemCall(
                                    url,
                                    'launch this url in your browser',
                                    ClientGUIExecutableActions.OpenExternallyURLDefault, self, url
                                )
                            )
                            
                            copy_submenu_template_items.append(
                                ClientGUIMenuButton.MenuTemplateItemCall(
                                    url,
                                    'copy this url to your clipboard',
                                    CG.client_controller.pub, 'clipboard', 'text', url
                                )
                            )
                            
                            download_submenu_template_items.append(
                                ClientGUIMenuButton.MenuTemplateItemCall(
                                    url,
                                    'download this url in a downloader page',
                                    CG.client_controller.gui.ImportURL, url, 'external lookup urls'
                                )
                            )
                            
                        
                        submenu_template_items = [
                            ClientGUIMenuButton.MenuTemplateItemSubmenu(
                                'open',
                                open_submenu_template_items
                            ),
                            ClientGUIMenuButton.MenuTemplateItemSubmenu(
                                'copy',
                                copy_submenu_template_items
                            ),
                            ClientGUIMenuButton.MenuTemplateItemSubmenu(
                                'download',
                                download_submenu_template_items
                            )
                        ]
                        
                        self._menu_template_items.append(
                            ClientGUIMenuButton.MenuTemplateItemSubmenu(
                                menu_name,
                                submenu_template_items
                            )
                        )
                        
                    
                
            
            #
            
            tags = list( HydrusLists.MassUnion( ( parsed_post.GetTags() for parsed_post in self._parsed_posts ) ) )
            
            tag_sort = ClientTagSorting.TagSort( ClientTagSorting.SORT_BY_HUMAN_TAG, sort_order = CC.SORT_ASC )
            
            ClientTagSorting.SortTags( tag_sort, tags )
            
            self._tags = tags
            
            tag_menu_template_items = [
                ClientGUIMenuButton.MenuTemplateItemLabel(
                    tag,
                    tag
                ) for tag in tags
            ]
            
            self._menu_template_items.append( ClientGUIMenuButton.MenuTemplateItemSubmenu( 'tags', tag_menu_template_items ) )
            
            #
            
            hashes = HydrusLists.MassExtend( [ parsed_post.GetHashes() for parsed_post in self._parsed_posts ] )
            
            if len( hashes ) > 0:
                
                hashes_menu_template_items = [
                    ClientGUIMenuButton.MenuTemplateItemCall(
                        f'{hash_desc}: {hash.hex()}',
                        'copy this hash to your clipboard',
                        CG.client_controller.pub, 'clipboard', 'text', hash.hex()
                    ) for ( hash_desc, hash ) in hashes
                ]
                
                self._menu_template_items.append( ClientGUIMenuButton.MenuTemplateItemSubmenu( 'hashes', hashes_menu_template_items ) )
                
            
            #
            
            names_and_notes = HydrusLists.MassExtend( [ parsed_post.GetNamesAndNotes() for parsed_post in self._parsed_posts ] )
            
            if len( names_and_notes ) > 0:
                
                note_menu_template_items = [
                    ClientGUIMenuButton.MenuTemplateItemCall(
                        name,
                        'copy this note text to your clipboard',
                        CG.client_controller.pub, 'clipboard', 'text', note_text
                    ) for ( name, note_text ) in names_and_notes
                ]
                
                self._menu_template_items.append( ClientGUIMenuButton.MenuTemplateItemSubmenu( 'notes', note_menu_template_items ) )
                
            
            times = [ parsed_post.GetTimestamp( HC.TIMESTAMP_TYPE_MODIFIED_DOMAIN ) for parsed_post in self._parsed_posts ]
            
            times = [ time for time in times if time is not None ]
            
            if len( times ) > 0:
                
                time_menu_template_items = [
                    ClientGUIMenuButton.MenuTemplateItemCall(
                        HydrusTime.TimestampToPrettyTime( timestamp ),
                        'copy this time to your clipboard',
                        CG.client_controller.pub, 'clipboard', 'text', HydrusTime.TimestampToPrettyTime( timestamp )
                    ) for timestamp in times
                ]
                
                self._menu_template_items.append( ClientGUIMenuButton.MenuTemplateItemSubmenu( 'times', time_menu_template_items ) )
                
            
        
        self._metadata_button.setEnabled( len( self._menu_template_items ) > 0 )
        
    
    def SetJobStatus( self, job_status: ClientThreading.JobStatus ):
        
        with self._lock:
            
            self._job_status = job_status
            self._parsed_posts = []
            
        
        # do a qtimer instead???
        
        CG.client_controller.gui.RegisterUIUpdateWindow( self )
        
    

class ExternalLookupTagsPanel( QW.QWidget ):
    
    mouseActivationOccurred = QC.Signal()
    
    def __init__( self, parent, service_key, activate_callable ):
        
        super().__init__( parent )
        
        self._service_key = service_key
        self._media = []
        self._last_fetched_tags = []
        
        self._external_lookup_choice = ClientGUICommon.BetterChoice( self )
        
        self._external_lookup_choice.setEnabled( False )
        
        self._have_fetched = False
        
        self._fetch_button = ClientGUICommon.BetterButton( self, 'fetch tags', self.FetchTags )
        
        self._fetch_button.setEnabled( False )
        
        self._script_management = ClientGUIParsingLegacy.ScriptManagementControl( self )
        self._external_lookup_status = ExternalLookupStatusWidget( self )
        
        self._tags = ListBoxTagsSuggestionsFavourites( self, self._service_key, activate_callable, sort_tags = True )
        
        self._add_all = ClientGUICommon.BetterButton( self, 'add all', self._tags.ActivateAll )
        
        vbox = QP.VBoxLayout()
        
        QP.AddToLayout( vbox, self._external_lookup_choice, CC.FLAGS_EXPAND_PERPENDICULAR )
        QP.AddToLayout( vbox, self._fetch_button, CC.FLAGS_EXPAND_PERPENDICULAR )
        QP.AddToLayout( vbox, self._script_management, CC.FLAGS_EXPAND_PERPENDICULAR )
        QP.AddToLayout( vbox, self._external_lookup_status, CC.FLAGS_EXPAND_PERPENDICULAR )
        QP.AddToLayout( vbox, self._add_all, CC.FLAGS_EXPAND_PERPENDICULAR )
        QP.AddToLayout( vbox, self._tags, CC.FLAGS_EXPAND_BOTH_WAYS )
        
        self._script_management.setVisible( False )
        
        self._SetTags( [] )
        
        self.setLayout( vbox )
        
        self._FetchScripts()
        
        self._tags.mouseActivationOccurred.connect( self.mouseActivationOccurred )
        
    
    def _FetchScripts( self ):
        
        # TODO: when you ditch lookup scripts this no longer needs to be async
        def do_it():
            
            def qt_code():
                
                all_gubbins_to_show = list( CG.client_controller.new_options.GetTagSuggestionExecutableIdsAndNames() )
                all_gubbins_to_show.extend( scripts )
                
                if len( all_gubbins_to_show ) == 0:
                    
                    self._external_lookup_choice.addItem( 'no lookups in this client!', None )
                    self._external_lookup_choice.setEnabled( False )
                    self._fetch_button.setEnabled( False )
                    
                else:
                    
                    for item in all_gubbins_to_show:
                        
                        if isinstance( item, HydrusSerialisable.IdAndName ):
                            
                            self._external_lookup_choice.addItem( item.name, item )
                            
                        else:
                            
                            self._external_lookup_choice.addItem( item.GetName(), item )
                            
                        
                    
                    self._external_lookup_choice.setCurrentIndex( 0 )
                    
                    self._external_lookup_choice.setEnabled( True )
                    self._fetch_button.setEnabled( True )
                    
                
            
            scripts = ClientParsingLegacy.LookupScriptsCache.instance().GetScripts()
            
            CG.client_controller.CallAfterQtSafe( self, qt_code )
            
        
        self._external_lookup_choice.setEnabled( False )
        self._fetch_button.setEnabled( False )
        
        CG.client_controller.CallToThread( do_it )
        
    
    def _SetTags( self, tags ):
        
        self._last_fetched_tags = tags
        
        self._UpdateTagDisplay()
        
    
    def _UpdateTagDisplay( self ):
        
        tags = FilterSuggestedTagsForMedia( ClientTags.TAG_DISPLAY_STORAGE, self._last_fetched_tags, self._media, self._service_key )
        
        self._tags.SetTags( tags )
        
        if len( tags ) == 0:
            
            self._add_all.setEnabled( False )
            
        else:
            
            self._add_all.setEnabled( True )
            
        
    
    def FetchTags( self ):
        
        item: ClientParsingLegacy.ParseRootFileLookup | HydrusSerialisable.IdAndName | None = self._external_lookup_choice.GetValue()
        
        if item is None:
            
            return
            
        
        if isinstance( item, ClientParsingLegacy.ParseRootFileLookup ):
            
            self.FetchTagsLookupScript( item )
            
        else:
            
            self.FetchTagsExternalCall( item )
            
        
    
    def FetchTagsLookupScript( self, script: ClientParsingLegacy.ParseRootFileLookup ):
        
        def work_callable():
            
            parsed_post = script.DoQuery( job_status, file_identifier )
            
            tags = list( parsed_post.GetTags() )
            
            tag_sort = ClientTagSorting.TagSort( ClientTagSorting.SORT_BY_HUMAN_TAG, sort_order = CC.SORT_ASC )
            
            ClientTagSorting.SortTags( tag_sort, tags )
            
            return tags
            
        
        def publish_callable( tags ):
            
            self._SetTags( tags )
            
            self._have_fetched = True
            
        
        def errback_callable( etype, value, tb ):
            
            message = 'Sorry, had trouble running that lookup script! Detailed error should be in a new popup on main gui!'
            
            ClientGUIDialogsMessage.ShowWarning( self, message )
            
            HydrusData.ShowExceptionTuple( etype, value, tb, do_wait = False )
            
        
        def ui_restoration_callable():
            
            self._fetch_button.setEnabled( True )
            
        
        if script.UsesUserInput():
            
            message = 'Enter the custom input for the file lookup script.'
            
            try:
                
                file_identifier = ClientGUIDialogsQuick.EnterText( self, message )
                
            except HydrusExceptions.CancelledException:
                
                return
                
            
        else:
            
            ( m, ) = self._media
            
            file_identifier = script.ConvertMediaToFileIdentifier( m )
            
        
        self._fetch_button.setEnabled( False )
        self._script_management.setVisible( True )
        self._external_lookup_status.setVisible( False )
        self._SetTags( [] )
        
        stop_time = HydrusTime.GetNow() + 30
        
        job_status = ClientThreading.JobStatus( cancellable = True, stop_time = stop_time )
        
        self._script_management.SetJobStatus( job_status )
        
        job = ClientGUIAsync.AsyncQtJob( self, work_callable, publish_callable, errback_callable = errback_callable, ui_restoration_callable = ui_restoration_callable )
        
        job.start()
        
    
    def FetchTagsExternalCall( self, id_and_name: HydrusSerialisable.IdAndName ):
        
        def work_callable():
            
            parsed_posts = ClientExecutableActions.GetMetadataForSingleFile( CG.client_controller.executable_manager, id_and_name, media_result, job_status = job_status )
            
            return parsed_posts
            
        
        def publish_callable( parsed_posts ):
            
            self._external_lookup_status.SetParsedPosts( parsed_posts )
            
            tags = list( HydrusLists.MassUnion( ( parsed_post.GetTags() for parsed_post in parsed_posts ) ) )
            
            tag_sort = ClientTagSorting.TagSort( ClientTagSorting.SORT_BY_HUMAN_TAG, sort_order = CC.SORT_ASC )
            
            ClientTagSorting.SortTags( tag_sort, tags )
            
            self._SetTags( tags )
            
            self._have_fetched = True
            
        
        def errback_callable( etype, value, tb ):
            
            if etype == HydrusExceptions.CancelledException:
                
                pass
                
            else:
                
                message = 'Sorry, had trouble running that external call! Detailed error should be in the log! What I see:'
                message += '\n\n'
                message += f'{etype}: {value}'
                
                ClientGUIDialogsMessage.ShowWarning( self, message )
                
                HydrusData.PrintExceptionTuple( etype, value, tb, do_wait = False )
                
            
        
        def ui_restoration_callable():
            
            self._fetch_button.setEnabled( True )
            
        
        self._fetch_button.setEnabled( False )
        self._script_management.setVisible( False )
        self._external_lookup_status.setVisible( True )
        self._SetTags( [] )
        
        ( m, ) = self._media
        
        media_result = m.GetMediaResult()
        
        job_status = ClientThreading.JobStatus( cancellable = True )
        
        self._external_lookup_status.SetJobStatus( job_status )
        
        # maybe we want some UI for this, including cancel tech?
        
        job = ClientGUIAsync.AsyncQtJob( self, work_callable, publish_callable, errback_callable = errback_callable, ui_restoration_callable = ui_restoration_callable )
        
        job.start()
        
    
    def MediaUpdated( self ):
        
        self._UpdateTagDisplay()
        
    
    def SetMedia( self, media ):
        
        self._media = media
        
        self._UpdateTagDisplay()
        
    
    def TakeFocusForUser( self ):
        
        if self._have_fetched:
            
            self._tags.TakeFocusForUser()
            
        else:
            
            self._fetch_button.setFocus( QC.Qt.FocusReason.OtherFocusReason )
            
        
    

class SuggestedTagsPanel( QW.QWidget ):
    
    mouseActivationOccurred = QC.Signal()
    
    def __init__( self, parent, service_key, tag_presentation_location, handling_one_media, activate_callable ):
        
        super().__init__( parent )
        
        self._service_key = service_key
        self._tag_presentation_location = tag_presentation_location
        self._media = []
        
        self._new_options = CG.client_controller.new_options
        
        layout_mode = self._new_options.GetNoneableString( 'suggested_tags_layout' )
        
        self._notebook = None
        
        if layout_mode == 'notebook':
            
            self._notebook = ClientGUICommon.BetterNotebook( self )
            
            panel_parent = self._notebook
            
        else:
            
            panel_parent = self
            
        
        panels = []
        
        self._favourite_tags = None
        
        favourites = CG.client_controller.new_options.GetSuggestedTagsMostUsed( self._service_key )
        
        if len( favourites ) > 0:
            
            self._favourite_tags = MostUsedTagsPanel( panel_parent, service_key, self._tag_presentation_location, activate_callable )
            
            self._favourite_tags.mouseActivationOccurred.connect( self.mouseActivationOccurred )
            
            panels.append( ( 'most used', self._favourite_tags ) )
            
        
        self._related_tags = None
        
        if self._new_options.GetBoolean( 'show_related_tags' ):
            
            self._related_tags = RelatedTagsPanel( panel_parent, service_key, activate_callable )
            
            self._related_tags.mouseActivationOccurred.connect( self.mouseActivationOccurred )
            
            panels.append( ( 'related', self._related_tags ) )
            
        
        self._external_lookup_tags = None
        
        # TODO: Update this when removing file_lookup_scripts
        we_have_at_least_one_external_callable_to_show = True or len( self._new_options.GetTagSuggestionExecutableIdsAndNames() ) > 0
        
        if self._new_options.GetBoolean( 'show_file_lookup_script_tags' ) and handling_one_media and we_have_at_least_one_external_callable_to_show:
            
            self._external_lookup_tags = ExternalLookupTagsPanel( panel_parent, service_key, activate_callable )
            
            self._external_lookup_tags.mouseActivationOccurred.connect( self.mouseActivationOccurred )
            
            panels.append( ( 'external lookups', self._external_lookup_tags ) )
            
        
        self._recent_tags = None
        
        if self._new_options.GetNoneableInteger( 'num_recent_tags' ) is not None:
            
            self._recent_tags = RecentTagsPanel( panel_parent, service_key, activate_callable )
            
            self._recent_tags.mouseActivationOccurred.connect( self.mouseActivationOccurred )
            
            panels.append( ( 'recent', self._recent_tags ) )
            
        
        hbox = QP.HBoxLayout()
        
        if layout_mode == 'notebook':
            
            for ( name, panel ) in panels:
                
                self._notebook.addTab( panel, name )
                
            
            QP.AddToLayout( hbox, self._notebook, CC.FLAGS_EXPAND_BOTH_WAYS )
            
            name_to_page_dict = {
                'favourites' : self._favourite_tags,
                'most used' : self._favourite_tags,
                'related' : self._related_tags,
                'file_lookup_scripts' : self._external_lookup_tags,
                'recent' : self._recent_tags
            }
            
            default_suggested_tags_notebook_page = self._new_options.GetString( 'default_suggested_tags_notebook_page' )
            
            choice = name_to_page_dict.get( default_suggested_tags_notebook_page, None )
            
            if choice is not None:
                
                self._notebook.setCurrentWidget( choice )
                
            
            self._notebook.currentChanged.connect( self._UpdateRelatedTagsIfVisible )
            
        elif layout_mode == 'columns':
            
            for ( name, panel ) in panels:
                
                box_panel = ClientGUICommon.StaticBox( self, name )
                
                box_panel.Add( panel, CC.FLAGS_EXPAND_BOTH_WAYS )
                
                QP.AddToLayout( hbox, box_panel, CC.FLAGS_EXPAND_PERPENDICULAR )
                
            
        
        self.setLayout( hbox )
        
        if len( panels ) == 0:
            
            self.hide()
            
        else:
            
            self._UpdateRelatedTagsIfVisible()
            
        
    
    def _UpdateRelatedTagsIfVisible( self ):
        
        if self._related_tags is not None:
            
            if self._related_tags.isVisible():
                
                self._related_tags.NotifyUserLooking()
                
            
        
    
    def MediaUpdated( self ):
        
        if self._favourite_tags is not None:
            
            self._favourite_tags.MediaUpdated()
            
        
        if self._recent_tags is not None:
            
            self._recent_tags.MediaUpdated()
            
        
        if self._external_lookup_tags is not None:
            
            self._external_lookup_tags.MediaUpdated()
            
        
        if self._related_tags is not None:
            
            self._related_tags.MediaUpdated()
            
        
    
    def NotifyPageChange( self ):
        
        if self.isVisible():
            
            self._UpdateRelatedTagsIfVisible()
            
        
    
    def RefreshRelatedThorough( self ):
        
        if self._related_tags is not None:
            
            self._related_tags.RefreshThorough()
            
        
    
    def SetMedia( self, media ):
        
        self._media = media
        
        if self._favourite_tags is not None:
            
            self._favourite_tags.SetMedia( media )
            
        
        if self._recent_tags is not None:
            
            self._recent_tags.SetMedia( media )
            
        
        if self._external_lookup_tags is not None:
            
            self._external_lookup_tags.SetMedia( media )
            
        
        if self._related_tags is not None:
            
            self._related_tags.SetMedia( media )
            
        
    
    def SetSelectedTags( self, tags ):
        
        if self._related_tags is not None:
            
            self._related_tags.SetSelectedTags( tags )
            
        
    
    def TakeFocusForUser( self, command ):
        
        if command == CAC.SIMPLE_SHOW_AND_FOCUS_MANAGE_TAGS_FAVOURITE_TAGS:
            
            panel = self._favourite_tags
            
        elif command == CAC.SIMPLE_SHOW_AND_FOCUS_MANAGE_TAGS_RELATED_TAGS:
            
            panel = self._related_tags
            
        elif command == CAC.SIMPLE_SHOW_AND_FOCUS_MANAGE_TAGS_FILE_LOOKUP_SCRIPT_TAGS:
            
            panel = self._external_lookup_tags
            
        elif command == CAC.SIMPLE_SHOW_AND_FOCUS_MANAGE_TAGS_RECENT_TAGS:
            
            panel = self._recent_tags
            
        
        if panel is not None:
            
            if self._notebook is not None:
                
                self._notebook.SelectPage( panel )
                
            
            panel.TakeFocusForUser()
            
        
    
