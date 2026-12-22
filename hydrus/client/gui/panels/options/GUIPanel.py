from qtpy import QtWidgets as QW

from hydrus.core import HydrusConstants as HC

from hydrus.client import ClientConstants as CC
from hydrus.client import ClientGlobals as CG
from hydrus.client.gui import ClientGUIFunctions
from hydrus.client.gui import ClientGUITopLevelWindowsPanels
from hydrus.client.gui import QtPorting as QP
from hydrus.client.gui.lists import ClientGUIListConstants as CGLC
from hydrus.client.gui.lists import ClientGUIListCtrl
from hydrus.client.gui.panels import ClientGUIScrolledPanelsEdit
from hydrus.client.gui.panels.options import ClientGUIOptionsPanelBase
from hydrus.client.gui.widgets import ClientGUICommon

class GUIPanel( ClientGUIOptionsPanelBase.OptionsPagePanel ):
    
    def __init__( self, parent ):
        
        super().__init__( parent )
        
        self._main_gui_panel = ClientGUICommon.StaticBox( self, 'main window' )
        
        self._app_display_name = QW.QLineEdit( self._main_gui_panel )
        self._app_display_name.setToolTip( ClientGUIFunctions.WrapToolTip( 'This is placed in every window title, with current version name. Rename if you want to personalise or differentiate.' ) )
        
        self._confirm_client_exit = QW.QCheckBox( self._main_gui_panel )
        
        self._test_session_exit_signal = QW.QCheckBox( self._main_gui_panel )
        tt = 'This will listen for the OS telling the program a user log-off is imminent and start a quick shut down. Some wilder Window Managers out there may be sending this signal at times other than a log-off, so please test this out and let me know if your hydrus suddenly shuts off at random times!'
        self._test_session_exit_signal.setToolTip( ClientGUIFunctions.WrapToolTip( tt ) )
        
        #
        
        self._misc_panel = ClientGUICommon.StaticBox( self, 'misc' )
        
        self._always_show_iso_time = QW.QCheckBox( self._misc_panel )
        tt = 'In many places across the program (typically import status lists), the client will state a timestamp as "5 days ago". If you would prefer a standard ISO string, like "2018-03-01 12:40:23", check this.'
        self._always_show_iso_time.setToolTip( ClientGUIFunctions.WrapToolTip( tt ) )
        
        self._use_qt_locale_for_human_int = QW.QCheckBox( self._misc_panel )
        tt = 'Try to render integers with your locale (as seen in _help->about_), rather than the English 1,234,567. hydev is interested in how this works out.'
        self._use_qt_locale_for_human_int.setToolTip( ClientGUIFunctions.WrapToolTip( tt ) )
        
        self._not_make_child_frames_qt_tool = QW.QCheckBox( self._misc_panel )
        tt = 'By default, small non-dialog windows like "services->review" are supposed to have no taskbar entry, stay on top of their parent window nicely, and still look good. This is achieved by setting a certain flag. If you have issues with this such as unusual close buttons or flickering/layout issues, try checking this to set them back to the old non-tool mode.'
        self._not_make_child_frames_qt_tool.setToolTip( ClientGUIFunctions.WrapToolTip( tt ) )
        
        self._force_enter_on_radio_buttons_to_do_dialog_ok = QW.QCheckBox( self._misc_panel )
        tt = 'In some OSes, the Enter/Return keys on a radio button list simply re-selects the focused radio button. In others, the Enter/Return is promoted up to trigger a dialog ok. If the do-nothing action here drives you nuts, for instance on advanced delete file dialogs, check this and an Enter will trigger dialog ok.'
        self._force_enter_on_radio_buttons_to_do_dialog_ok.setToolTip( ClientGUIFunctions.WrapToolTip( tt ) )
        
        self._menu_choice_buttons_can_mouse_scroll = QW.QCheckBox( self._misc_panel )
        tt = 'Many buttons that produce menus when clicked are also "scrollable", so if you wheel your mouse over them, the selection will scroll through the underlying menu. If this is annoying for you, turn it off here!'
        self._menu_choice_buttons_can_mouse_scroll.setToolTip( ClientGUIFunctions.WrapToolTip( tt ) )
        
        self._use_native_menubar = QW.QCheckBox( self._misc_panel )
        tt = 'macOS and some Linux allows to embed the main GUI menubar into the OS. This can be buggy! Requires restart. Note that, in case this goes wrong, by default Ctrl+Shift+O should open this options dialog--confirm that before you try this!'
        self._use_native_menubar.setToolTip( ClientGUIFunctions.WrapToolTip( tt ) )
        
        self._human_bytes_sig_figs = ClientGUICommon.BetterSpinBox( self._misc_panel, min = 1, max = 6 )
        self._human_bytes_sig_figs.setToolTip( ClientGUIFunctions.WrapToolTip( 'When the program presents a bytes size above 1KB, like 21.3KB or 4.11GB, how many total digits do we want in the number? 2 or 3 is best.') )
        
        self._do_macos_debug_dialog_menus = QW.QCheckBox( self._misc_panel )
        self._do_macos_debug_dialog_menus.setToolTip( ClientGUIFunctions.WrapToolTip( 'There is a bug in Big Sur Qt regarding interacting with some menus in dialogs. The menus show but cannot be clicked. This shows the menu items in a debug dialog instead.' ) )
        
        self._use_qt_file_dialogs = QW.QCheckBox( self._misc_panel )
        self._use_qt_file_dialogs.setToolTip( ClientGUIFunctions.WrapToolTip( 'If you get crashes opening file/directory dialogs, try this.' ) )
        
        self._remember_options_window_panel = QW.QCheckBox( self._misc_panel )
        self._remember_options_window_panel.setToolTip( ClientGUIFunctions.WrapToolTip( 'This will cause the options window (this one) to reopen at the last panel you were looking at when it was closed.' ) )
        
        self._options_search_bar_top_of_window = ClientGUICommon.BetterChoice( self._misc_panel )
        self._options_search_bar_top_of_window.setToolTip( ClientGUIFunctions.WrapToolTip( 'Relocate the built in options search bar. Requires applying and re-opening this dialog to update.' ) )
        
        self._options_search_bar_top_of_window.addItem( 'top of this window', True )
        self._options_search_bar_top_of_window.addItem( 'bottom of this window', False )
        
        none_phrase = f'use fastest detected ({CG.client_controller.gui.GetFastestRefreshRate():.2f}Hz)'
        
        self._forced_animation_framerate = ClientGUICommon.NoneableSpinCtrl( self._misc_panel, 60, min = 1, max = 10000, none_phrase = none_phrase, unit = 'Hz' )
        self._forced_animation_framerate.setToolTip( ClientGUIFunctions.WrapToolTip( 'This should update as soon as you close the options dialog; no client restart needed.' ) )
        
        #
        
        frame_locations_panel = ClientGUICommon.StaticBox( self, 'frame locations' )
        
        self._disable_get_safe_position_test = QW.QCheckBox( self._misc_panel )
        self._disable_get_safe_position_test.setToolTip( ClientGUIFunctions.WrapToolTip( 'If your windows keep getting \'rescued\' despite being in a good location, try this.' ) )
        
        self._fuzzy_relocate_on_get_safe_position_test = QW.QCheckBox( self._misc_panel )
        self._fuzzy_relocate_on_get_safe_position_test.setToolTip( ClientGUIFunctions.WrapToolTip( 'Checked by default to add a padding to rescued window positions to be safe about relocating them. Uncheck to place rescued windows at the exact edge of the detected screen, which may be wrong on some systems.' ) )
        
        self._fuzzy_relocate_on_get_safe_position_test_only_for_self_sizing_media_viewer_canvas = QW.QCheckBox( self._misc_panel )
        self._fuzzy_relocate_on_get_safe_position_test_only_for_self_sizing_media_viewer_canvas.setToolTip( ClientGUIFunctions.WrapToolTip( 'Unchecked by default to prevent the above padding behaviour when sizing media viewer windows to their media. Check to enable this behaviour again in that specific case.' ) )
        
        self._save_media_viewer_window_size_and_position_on_close = QW.QCheckBox( self._misc_panel )
        self._save_media_viewer_window_size_and_position_on_close.setToolTip( ClientGUIFunctions.WrapToolTip( 'If you want to save media viewer size when closing the window in addition to when it gets resized/moved normally, check this box. Can be useful behaviour when using multiple open media viewers.' ) )
        
        self._forgive_frame_gubbins_fuzzy_padding = ClientGUICommon.BetterSpinBox( self._misc_panel, min = 0, max = 100 )
        self._forgive_frame_gubbins_fuzzy_padding.setToolTip( ClientGUIFunctions.WrapToolTip( 'Controls the amount of fuzziness added to the rescued window positions. This applies to both of the above 2 options.' ) )
        
        model: ClientGUIListCtrl.HydrusListItemModel[ tuple ] = ClientGUIListCtrl.HydrusListItemModel( self, CGLC.COLUMN_LIST_FRAME_LOCATIONS.ID, self._GetPrettyFrameLocationInfo, self._GetPrettyFrameLocationInfo )
        
        self._frame_locations_panel = ClientGUIListCtrl.BetterListCtrlPanel( frame_locations_panel )
        
        self._frame_locations = ClientGUIListCtrl.BetterListCtrlTreeView( self._frame_locations_panel, 12, model, activation_callback = self.EditFrameLocations )
        
        self._frame_locations_panel.SetListCtrl( self._frame_locations )
        
        self._frame_locations_panel.AddButton( 'edit', self.EditFrameLocations, enabled_only_on_single_selection = True )
        self._frame_locations_panel.AddSeparator()
        self._frame_locations_panel.AddButton( 'flip remember size', self._FlipRememberSize, enabled_only_on_selection = True )
        self._frame_locations_panel.AddButton( 'flip remember position', self._FlipRememberPosition, enabled_only_on_selection = True )
        self._frame_locations_panel.NewButtonRow()
        self._frame_locations_panel.AddButton( 'reset last size', self._ResetLastSize, enabled_only_on_selection = True )
        self._frame_locations_panel.AddButton( 'reset last position', self._ResetLastPosition, enabled_only_on_selection = True )
        
        #
        
        self._new_options = CG.client_controller.new_options
        
        self._app_display_name.setText( self._new_options.GetString( 'app_display_name' ) )
        
        self._confirm_client_exit.setChecked( self._new_options.GetBoolean( 'confirm_client_exit' ) )
        self._test_session_exit_signal.setChecked( self._new_options.GetBoolean( 'test_session_exit_signal' ) )
        
        self._always_show_iso_time.setChecked( self._new_options.GetBoolean( 'always_show_iso_time' ) )
        self._not_make_child_frames_qt_tool.setChecked( not self._new_options.GetBoolean( 'make_child_frames_qt_tool' ) )
        self._use_qt_locale_for_human_int.setChecked( self._new_options.GetBoolean( 'use_qt_locale_for_human_int' ) )
        self._force_enter_on_radio_buttons_to_do_dialog_ok.setChecked( self._new_options.GetBoolean( 'force_enter_on_radio_buttons_to_do_dialog_ok' ) )
        self._menu_choice_buttons_can_mouse_scroll.setChecked( self._new_options.GetBoolean( 'menu_choice_buttons_can_mouse_scroll' ) )
        self._use_native_menubar.setChecked( self._new_options.GetBoolean( 'use_native_menubar' ) )
        
        self._human_bytes_sig_figs.setValue( self._new_options.GetInteger( 'human_bytes_sig_figs' ) )
        
        self._do_macos_debug_dialog_menus.setChecked( self._new_options.GetBoolean( 'do_macos_debug_dialog_menus' ) )
        self._use_qt_file_dialogs.setChecked( self._new_options.GetBoolean( 'use_qt_file_dialogs' ) )
        self._remember_options_window_panel.setChecked( self._new_options.GetBoolean( 'remember_options_window_panel' ) )
        
        self._options_search_bar_top_of_window.SetValue( self._new_options.GetBoolean( 'options_search_bar_top_of_window' ) )
        
        self._forced_animation_framerate.SetValue( self._new_options.GetNoneableInteger( 'forced_animation_framerate' ) )
        
        self._disable_get_safe_position_test.setChecked( self._new_options.GetBoolean( 'disable_get_safe_position_test' ) )
        self._fuzzy_relocate_on_get_safe_position_test.setChecked( self._new_options.GetBoolean( 'fuzzy_relocate_on_get_safe_position_test' ) )
        
        self._fuzzy_relocate_on_get_safe_position_test_only_for_self_sizing_media_viewer_canvas.setChecked( self._new_options.GetBoolean( 'fuzzy_relocate_on_get_safe_position_test_only_for_self_sizing_media_viewer_canvas' ) )
        
        self._forgive_frame_gubbins_fuzzy_padding.setValue( self._new_options.GetInteger( 'forgive_frame_gubbins_fuzzy_padding' ) )
        
        self._save_media_viewer_window_size_and_position_on_close.setChecked( self._new_options.GetBoolean( 'save_media_viewer_window_size_and_position_on_close' ) )
        
        for ( name, info ) in self._new_options.GetFrameLocations():
            
            listctrl_data = QP.ListsToTuples( [ name ] + list( info ) )
            
            self._frame_locations.AddData( listctrl_data )
            
        
        self._frame_locations.Sort()
        
        #
        
        rows = []
        
        rows.append( ( 'Application display name: ', self._app_display_name ) )
        rows.append( ( 'Confirm client exit: ', self._confirm_client_exit ) )
        rows.append( ( 'TEST: Try new log-off detection for clean exit: ', self._test_session_exit_signal ) )
        
        gridbox = ClientGUICommon.WrapInGrid( self._main_gui_panel, rows )
        
        self._main_gui_panel.Add( gridbox, CC.FLAGS_EXPAND_SIZER_PERPENDICULAR )
        
        rows = []
        
        rows.append( ( 'Prefer ISO time ("2018-03-01 12:40:23") to "5 days ago": ', self._always_show_iso_time ) )
        rows.append( ( 'Force that hitting Enter/Return on radio button lists triggers a dialog ok: ', self._force_enter_on_radio_buttons_to_do_dialog_ok ) )
        rows.append( ( 'Mouse wheel can "scroll" through menu buttons: ', self._menu_choice_buttons_can_mouse_scroll ) )
        rows.append( ( 'Use Native MenuBar (if available): ', self._use_native_menubar ) )
        rows.append( ( 'Remember last open options panel in this window: ', self._remember_options_window_panel ) )
        rows.append( ( 'Put the options search bar at the: ', self._options_search_bar_top_of_window ) )
        rows.append( ( 'UI animation framerate: ', self._forced_animation_framerate ) )
        rows.append( ( 'TEST: Use your locale for integer rendering: ', self._use_qt_locale_for_human_int ) )
        rows.append( ( 'EXPERIMENTAL: Bytes strings >1KB pseudo significant figures: ', self._human_bytes_sig_figs ) )
        rows.append( ( '(WINDOWS, USUALLY) BUGFIX: Set child windows as non-tool flagged: ', self._not_make_child_frames_qt_tool ) )
        rows.append( ( 'BUGFIX: If on macOS, show dialog menus in a debug menu: ', self._do_macos_debug_dialog_menus ) )
        rows.append( ( 'ANTI-CRASH BUGFIX: Use Qt file/directory selection dialogs, rather than OS native: ', self._use_qt_file_dialogs ) )
        
        gridbox = ClientGUICommon.WrapInGrid( self, rows )
        
        self._misc_panel.Add( gridbox, CC.FLAGS_EXPAND_SIZER_PERPENDICULAR )
        
        text = 'Here you can override the current and default values for many frame and dialog sizing and positioning variables.'
        text += '\n'
        text += 'This is an advanced control. If you aren\'t confident of what you are doing here, come back later!'
        
        st = ClientGUICommon.BetterStaticText( frame_locations_panel, label = text )
        st.setWordWrap( True )
        
        frame_locations_panel.Add( st, CC.FLAGS_EXPAND_PERPENDICULAR )
        
        rows = []
        
        rows.append( ( 'BUGFIX: Disable off-screen window rescue: ', self._disable_get_safe_position_test ) )
        rows.append( ( 'When rescuing, add top-left safety padding:', self._fuzzy_relocate_on_get_safe_position_test ) )
        rows.append( ( 'DEBUG: When rescuing resizing-to-media media viewer, add top-left safety padding:', self._fuzzy_relocate_on_get_safe_position_test_only_for_self_sizing_media_viewer_canvas ) )
        rows.append( ( 'DEBUG: top-left padding to use (px): ', self._forgive_frame_gubbins_fuzzy_padding ) )
        rows.append( ( 'Save media viewer window size and position on close: ', self._save_media_viewer_window_size_and_position_on_close ) )
        
        gridbox = ClientGUICommon.WrapInGrid( self, rows )
        
        frame_locations_panel.Add( gridbox, CC.FLAGS_EXPAND_SIZER_PERPENDICULAR )
        frame_locations_panel.Add( self._frame_locations_panel, CC.FLAGS_EXPAND_BOTH_WAYS )
        
        vbox = QP.VBoxLayout()
        
        QP.AddToLayout( vbox, self._main_gui_panel, CC.FLAGS_EXPAND_SIZER_PERPENDICULAR )
        QP.AddToLayout( vbox, self._misc_panel, CC.FLAGS_EXPAND_SIZER_PERPENDICULAR )
        QP.AddToLayout( vbox, frame_locations_panel, CC.FLAGS_EXPAND_BOTH_WAYS )
        
        self.setLayout( vbox )
        
    
    def _FlipRememberPosition( self ):
        
        existing_datas = self._frame_locations.GetData( only_selected = True )
        
        replacement_tuples = []
        
        for listctrl_list in existing_datas:
            
            ( name, remember_size, remember_position, last_size, last_position, default_gravity, default_position, maximised, fullscreen ) = listctrl_list
            
            remember_position = not remember_position
            
            new_listctrl_list = ( name, remember_size, remember_position, last_size, last_position, default_gravity, default_position, maximised, fullscreen )
            
            replacement_tuples.append( ( listctrl_list, new_listctrl_list ) )
            
        
        self._frame_locations.ReplaceDatas( replacement_tuples, sort_and_scroll = True )
        
    
    def _FlipRememberSize( self ):
        
        existing_datas = self._frame_locations.GetData( only_selected = True )
        
        replacement_tuples = []
        
        for listctrl_list in existing_datas:
            
            ( name, remember_size, remember_position, last_size, last_position, default_gravity, default_position, maximised, fullscreen ) = listctrl_list
            
            remember_size = not remember_size
            
            new_listctrl_list = ( name, remember_size, remember_position, last_size, last_position, default_gravity, default_position, maximised, fullscreen )
            
            replacement_tuples.append( ( listctrl_list, new_listctrl_list ) )
            
        
        self._frame_locations.ReplaceDatas( replacement_tuples, sort_and_scroll = True )
        
    
    def _ResetLastPosition( self ):
        
        existing_datas = self._frame_locations.GetData( only_selected = True )
        
        replacement_tuples = []
        
        for listctrl_list in existing_datas:
            
            ( name, remember_size, remember_position, last_size, last_position, default_gravity, default_position, maximised, fullscreen ) = listctrl_list
            
            last_position = None
            
            new_listctrl_list = ( name, remember_size, remember_position, last_size, last_position, default_gravity, default_position, maximised, fullscreen )
            
            replacement_tuples.append( ( listctrl_list, new_listctrl_list ) )
            
        
        self._frame_locations.ReplaceDatas( replacement_tuples, sort_and_scroll = True )
        
    
    def _ResetLastSize( self ):
        
        existing_datas = self._frame_locations.GetData( only_selected = True )
        
        replacement_tuples = []
        
        for listctrl_list in existing_datas:
            
            ( name, remember_size, remember_position, last_size, last_position, default_gravity, default_position, maximised, fullscreen ) = listctrl_list
            
            last_size = None
            
            new_listctrl_list = ( name, remember_size, remember_position, last_size, last_position, default_gravity, default_position, maximised, fullscreen )
            
            replacement_tuples.append( ( listctrl_list, new_listctrl_list ) )
            
        
        self._frame_locations.ReplaceDatas( replacement_tuples, sort_and_scroll = True )
        
    
    def _GetPrettyFrameLocationInfo( self, listctrl_gubbins: tuple ):
        
        ( name, remember_size, remember_position, last_size, last_pos, default_gravity, default_position, maximised, fullscreen ) = listctrl_gubbins
        
        pretty_name = name
        pretty_remember_size = 'yes' if remember_size else ''
        pretty_remember_position = 'yes' if remember_position else ''
        pretty_last_size = str( last_size ) if last_size is not None else ''
        pretty_last_pos = str( last_pos ) if last_pos is not None else ''
        
        ( x, y ) = default_gravity
        
        if x < 0 and y < 0:
            
            pretty_default_gravity = 'free to expand'
            
        else:
            
            gravs = []
            
            if x > 0:
                
                gravs.append( 'width' )
                
            
            if y > 0:
                
                gravs.append( 'height' )
                
            
            pretty_default_gravity = ', '.join( gravs ) + ' constrained'
            
        
        pretty_default_position = default_position
        pretty_maximised = 'yes' if maximised else ''
        pretty_fullscreen = 'yes' if fullscreen else ''
        
        return (
            pretty_name,
            pretty_remember_size,
            pretty_remember_position,
            pretty_last_size,
            pretty_last_pos,
            pretty_default_gravity,
            pretty_default_position,
            pretty_maximised,
            pretty_fullscreen
        )
        
    
    def EditFrameLocations( self ):
        
        data = self._frame_locations.GetTopSelectedData()
        
        if data is None:
            
            return
            
        
        listctrl_list = data
        
        title = 'set frame location information'
        
        with ClientGUITopLevelWindowsPanels.DialogEdit( self, title, frame_key = 'quick_entry_dialog' ) as dlg:
            
            panel = ClientGUIScrolledPanelsEdit.EditFrameLocationPanel( dlg, listctrl_list )
            
            dlg.SetPanel( panel )
            
            if dlg.exec() == QW.QDialog.DialogCode.Accepted:
                
                new_listctrl_list = panel.GetValue()
                
                self._frame_locations.ReplaceData( listctrl_list, new_listctrl_list, sort_and_scroll = True )
                
            
        
    
    def UpdateOptions( self ):
        
        self._new_options.SetBoolean( 'confirm_client_exit', self._confirm_client_exit.isChecked() )
        self._new_options.SetBoolean( 'test_session_exit_signal', self._test_session_exit_signal.isChecked() )
        self._new_options.SetBoolean( 'always_show_iso_time', self._always_show_iso_time.isChecked() )
        self._new_options.SetBoolean( 'make_child_frames_qt_tool', not self._not_make_child_frames_qt_tool.isChecked() )
        self._new_options.SetBoolean( 'use_qt_locale_for_human_int', self._use_qt_locale_for_human_int.isChecked() )
        self._new_options.SetBoolean( 'force_enter_on_radio_buttons_to_do_dialog_ok', self._force_enter_on_radio_buttons_to_do_dialog_ok.isChecked() )
        self._new_options.SetBoolean( 'menu_choice_buttons_can_mouse_scroll', self._menu_choice_buttons_can_mouse_scroll.isChecked() )
        self._new_options.SetBoolean( 'use_native_menubar', self._use_native_menubar.isChecked() )
        
        self._new_options.SetInteger( 'human_bytes_sig_figs', self._human_bytes_sig_figs.value() )
        
        app_display_name = self._app_display_name.text()
        
        if app_display_name == '':
            
            app_display_name = 'hydrus client'
            
        
        self._new_options.SetString( 'app_display_name', app_display_name )
        
        self._new_options.SetBoolean( 'do_macos_debug_dialog_menus', self._do_macos_debug_dialog_menus.isChecked() )
        self._new_options.SetBoolean( 'use_qt_file_dialogs', self._use_qt_file_dialogs.isChecked() )
        self._new_options.SetBoolean( 'remember_options_window_panel', self._remember_options_window_panel.isChecked() )
        self._new_options.SetBoolean( 'options_search_bar_top_of_window', self._options_search_bar_top_of_window.GetValue() )
        self._new_options.SetNoneableInteger( 'forced_animation_framerate', self._forced_animation_framerate.GetValue() )
        self._new_options.SetBoolean( 'disable_get_safe_position_test', self._disable_get_safe_position_test.isChecked() )
        self._new_options.SetBoolean( 'fuzzy_relocate_on_get_safe_position_test', self._fuzzy_relocate_on_get_safe_position_test.isChecked() )
        self._new_options.SetBoolean( 'fuzzy_relocate_on_get_safe_position_test_only_for_self_sizing_media_viewer_canvas', self._fuzzy_relocate_on_get_safe_position_test_only_for_self_sizing_media_viewer_canvas.isChecked() )
        self._new_options.SetInteger( 'forgive_frame_gubbins_fuzzy_padding', self._forgive_frame_gubbins_fuzzy_padding.value() )
        self._new_options.SetBoolean( 'save_media_viewer_window_size_and_position_on_close', self._save_media_viewer_window_size_and_position_on_close.isChecked() )
        
        for listctrl_list in self._frame_locations.GetData():
            
            ( name, remember_size, remember_position, last_size, last_position, default_gravity, default_position, maximised, fullscreen ) = listctrl_list
            
            self._new_options.SetFrameLocation( name, remember_size, remember_position, last_size, last_position, default_gravity, default_position, maximised, fullscreen )
            
        
    
