import collections.abc
import typing

from qtpy import QtCore as QC
from qtpy import QtWidgets as QW
from qtpy import QtGui as QG

from hydrus.core import HydrusConstants as HC
from hydrus.core import HydrusData
from hydrus.core import HydrusGlobals as HG
from hydrus.core import HydrusProfiling
from hydrus.core import HydrusText

from hydrus.client import ClientGlobals as CG

from hydrus.client.gui import QtPorting as QP
from hydrus.client.gui import ClientGUIFunctions

LAST_MOUSE_CLICK_BUTTON = QC.Qt.MouseButton.LeftButton

P = typing.ParamSpec( 'P' )

def AddLastClickMemory( gui_item ):
    
    class _ClickMemoryFilter( QC.QObject ):
        
        def eventFilter( self, watched: QC.QObject, event: QC.QEvent ) -> bool:
            
            if event.type() == QC.QEvent.Type.MouseButtonPress:
                
                event = typing.cast( QG.QMouseEvent, event )
                
                global LAST_MOUSE_CLICK_BUTTON
                
                LAST_MOUSE_CLICK_BUTTON = event.button()
                
            
            return False
            
        
    
    filter_obj = _ClickMemoryFilter( gui_item )
    
    gui_item.installEventFilter( filter_obj )
    
    return filter_obj
    

def AppendMenu( menu: QW.QMenu, submenu: QW.QMenu, label: str ):
    
    RemoveFinalSeparator( submenu )
    
    label = SanitiseLabel( label )
    
    submenu.setTitle( label )
    menu_action = menu.addMenu( submenu )
    
    return menu_action
    

def AppendMenuIconItem(
    menu: QW.QMenu,
    label: str,
    description: str,
    icon: QG.QIcon,
    menu_callable: collections.abc.Callable[ P, typing.Any ],
    *args: P.args,
    **kwargs: P.kwargs
):
    
    menu_item = QW.QAction( menu )
    
    SetMenuTexts( menu_item, label, description )
    
    menu_item.setIcon( icon )
    
    menu.addAction( menu_item )
    
    BindMenuItem( menu_item, menu_callable, *args, **kwargs )
    
    return menu_item
    

def AppendMenuCheckItem(
    menu: QW.QMenu,
    label: str,
    description: str,
    initial_value: bool,
    menu_callable: collections.abc.Callable[ P, typing.Any ],
    *args: P.args,
    **kwargs: P.kwargs
):
    
    menu_item = QW.QAction( menu )
    
    SetMenuTexts( menu_item, label, description )
    
    menu_item.setCheckable( True )
    menu_item.setChecked( initial_value )
    
    menu.addAction( menu_item )
    
    BindMenuItem( menu_item, menu_callable, *args, **kwargs )
    
    return menu_item
    

def AppendMenuSlider(
    menu: QW.QMenu,
    label: str,
    description: str,
    initial_value: int,
    min_value: int,
    max_value: int,
    step: int,
    value_changed_callable: collections.abc.Callable[ [ int ], typing.Any ],
    min_width_chars: int | None = None
):
    
    slider_menu_item = QW.QWidgetAction( menu )
    
    widget = QW.QWidget( menu )
    
    hbox = QW.QHBoxLayout( widget )
    hbox.setContentsMargins( 8, 4, 8, 4 )
    hbox.setSpacing( 6 )
    
    label_widget = QW.QLabel( label, widget )
    label_widget.setToolTip( ClientGUIFunctions.WrapToolTip( description ) )
    
    slider = QW.QSlider( QC.Qt.Orientation.Horizontal, widget )
    slider.setMinimum( min_value )
    slider.setMaximum( max_value )
    slider.setSingleStep( step )
    slider.setPageStep( step * 5 )
    slider.setValue( initial_value )
    slider.setToolTip( ClientGUIFunctions.WrapToolTip( description ) )
    
    if min_width_chars is not None:
        
        slider.setMinimumWidth( ClientGUIFunctions.ConvertTextToPixelWidth( slider, min_width_chars ) )
        
    
    value_label = QW.QLabel( str( initial_value ), widget )
    value_label.setMinimumWidth( 32 )
    value_label.setAlignment( QC.Qt.AlignmentFlag.AlignRight | QC.Qt.AlignmentFlag.AlignVCenter )
    
    def value_changed( value: int ):
        
        value_label.setText( str( value ) )
        value_changed_callable( value )
        
    
    slider.valueChanged.connect( value_changed )
    
    hbox.addWidget( label_widget )
    hbox.addWidget( slider, 1 )
    hbox.addWidget( value_label )
    
    slider_menu_item.setDefaultWidget( widget )
    
    menu.addAction( slider_menu_item )
    
    return slider_menu_item
    

def AppendMenuItem(
    menu: QW.QMenu,
    label: str,
    description: str,
    menu_callable: collections.abc.Callable[ P, typing.Any ],
    *args: P.args,
    **kwargs: P.kwargs
) -> QW.QAction:
    
    return AppendMenuItemRole(
        menu,
        label,
        description,
        QW.QAction.MenuRole.NoRole,
        menu_callable,
        *args,
        **kwargs
    )
    

def AppendMenuItemRole(
    menu: QW.QMenu,
    label: str,
    description: str,
    role: QW.QAction.MenuRole,
    menu_callable: collections.abc.Callable[ P, typing.Any ],
    *args: P.args,
    **kwargs: P.kwargs
) -> QW.QAction:
    
    menu_item = QW.QAction( menu )
    
    if HC.PLATFORM_MACOS:
        
        menu_item.setMenuRole( role )
        
    
    SetMenuTexts( menu_item, label, description )
    
    menu.addAction( menu_item )
    
    BindMenuItem( menu_item, menu_callable, *args, **kwargs )
    
    return menu_item
    

class LabelAction( QW.QAction ): pass

def AppendMenuLabel(
    menu: QW.QMenu,
    label: str,
    description: str = '',
    copy_text: str = '',
    no_copy: bool = False,
    make_it_bold: bool = False
) -> QW.QAction:
    
    if no_copy:
        
        description = ''
        
    else:
        
        if description == label:
            
            description = ''
            
        
        if copy_text == '':
            
            copy_text = label
            
        
        if description == '':
            
            description = f'copy "{copy_text}" to clipboard'
            
        
    
    menu_item = LabelAction( menu )
    
    SetMenuTexts( menu_item, label, description )
    
    if make_it_bold:
        
        font = menu_item.font()
        font.setBold( True )
        menu_item.setFont( font )
        
    
    menu.addAction( menu_item )
    
    if not no_copy:
        
        BindMenuItem( menu_item, CG.client_controller.pub, 'clipboard', 'text', copy_text )
        
    
    return menu_item
    

def AppendMenuOrItem(
    menu: QW.QMenu,
    submenu_name: str,
    menu_tuples: list[ tuple[ str, str, collections.abc.Callable | None ] ],
    sort_tuples: bool = True
):
    
    if sort_tuples:
        
        try:
            
            menu_tuples = sorted( menu_tuples )
            
        except Exception as e:
            
            pass
            
        
    
    if len( menu_tuples ) == 1:
        
        submenu = menu
        
        item_prefix = '{} '.format( submenu_name )
        
    else:
        
        submenu = GenerateMenu( menu )
        
        AppendMenu( menu, submenu, submenu_name )
        
        item_prefix = ''
        
    
    for ( label, description, call ) in menu_tuples:
        
        label = '{}{}'.format( item_prefix, label )
        
        if call is None:
            
            AppendMenuLabel( submenu, label, description )
            
        else:
            
            AppendMenuItem( submenu, label, description, call )
            
        
    

def AppendSeparator( menu: QW.QMenu ):
    
    num_items = len( menu.actions() )
    
    if num_items > 0:
        
        last_item = menu.actions()[-1]
        
        # got this once, who knows what happened, so we test for QAction now
        # 'PySide2.QtGui.QStandardItem' object has no attribute 'isSeparator'
        last_item_is_separator = isinstance( last_item, QW.QAction ) and last_item.isSeparator()
        
        if not last_item_is_separator:
            
            menu.addSeparator()
            
        
    

def BindMenuItem(
    menu_item: QW.QAction,
    menu_callable: collections.abc.Callable[ P, typing.Any ],
    *args: P.args,
    **kwargs: P.kwargs
):
    
    event_callable = GetEventCallable( menu_callable, *args, **kwargs )
    
    menu_item.triggered.connect( event_callable )
    

def DestroyMenu( menu: QW.QMenu | None ):
    
    if menu is None:
        
        return
        
    
    if QP.isValid( menu ):
        
        menu.deleteLater()
        
    

class StatusBarRedirectFilter( QC.QObject ):
    
    def eventFilter( self, watched: QC.QObject, event: QC.QEvent ) -> bool:
        
        try:
            
            if event.type() == QC.QEvent.Type.StatusTip:
                
                QW.QApplication.instance().sendEvent( CG.client_controller.gui, event )
                
                return True
                
            
        except Exception as e:
            
            HydrusData.ShowException( e )
            
            return True
            
        
        return False
        
    

def GenerateMenu( parent: QW.QWidget ) -> QW.QMenu:
    
    menu = QW.QMenu( parent.window() ) # menus are supposed to have TLW parents
    
    menu.setToolTipsVisible( True )
    
    menu.installEventFilter( StatusBarRedirectFilter( menu ) )
    
    return menu
    

def GetEventCallable(
    menu_callable: collections.abc.Callable[ P, typing.Any ],
    *args: P.args,
    **kwargs: P.kwargs
) -> collections.abc.Callable[ [ bool ], None ]:
    
    def event_callable( checked_state: bool ):
        
        if HydrusProfiling.IsProfileMode( 'ui' ):
            
            summary = 'Profiling menu: ' + repr( menu_callable )
            
            HydrusProfiling.Profile( summary, HydrusData.Call( menu_callable, *args, **kwargs ), min_duration_ms = HG.menu_profile_min_job_time_ms )
            
        else:
            
            menu_callable( *args, **kwargs )
            
        
    
    return event_callable
    

def RemoveFinalSeparator( menu: QW.QMenu ):
    
    num_items = len( menu.actions() )
    
    if num_items > 0:
        
        last_item = menu.actions()[-1]
        
        # got this once, who knows what happened, so we test for QAction now
        # 'PySide2.QtGui.QStandardItem' object has no attribute 'isSeparator'
        if isinstance( last_item, QW.QAction ):
            
            if last_item.isSeparator():
                
                menu.removeAction( last_item )
                
            
        
    

def SanitiseLabel( label: str ) -> str:
    
    if label == '':
        
        label = '-invalid label-'
        
    
    return label.replace( '&', '&&' )
    

def SetMenuItemLabel( menu_item: QW.QAction, label: str ):
    
    label = SanitiseLabel( label )
    
    menu_item.setText( label )
    

def SetMenuTexts( menu_item: QW.QAction, label: str, description: str ):
    
    unsanitized_label = label
    
    label = SanitiseLabel( label )
    
    elided_label = HydrusText.ElideText( label, 128, elide_center = True )
    
    menu_item.setText( elided_label )
    
    menu_item.setStatusTip( description )
    
    if label != elided_label:
        
        menu_item.setToolTip( ClientGUIFunctions.WrapToolTip( unsanitized_label ) + '\n\n' + description )
        
    elif description != label and description != '':
        
        menu_item.setToolTip( ClientGUIFunctions.WrapToolTip( description ) )
        
    
    menu_item.setWhatsThis( description )
    

def SetMenuTitle( menu: QW.QMenu, label: str ):
    
    label = SanitiseLabel( label )
    
    menu.setTitle( label )
    

def SpamItems(
    menu: QW.QMenu,
    labels_descriptions_and_calls: collections.abc.Collection[ tuple[ str, str, collections.abc.Callable[ [], typing.Any ] ] ],
    max_allowed: int
):
    
    if len( labels_descriptions_and_calls ) > max_allowed:
        
        num_to_show = max_allowed - 1
        
    else:
        
        num_to_show = max_allowed
        
    
    for ( label, description, call ) in list( labels_descriptions_and_calls )[:num_to_show]:
        
        AppendMenuItem( menu, label, description, call )
        
    
    if len( labels_descriptions_and_calls ) > num_to_show:
        
        # maybe one day this becomes a thing that extends the menu to show them all
        
        AppendMenuLabel( menu, '{} more...'.format( len( labels_descriptions_and_calls ) - num_to_show ) )
        
    

def SpamLabels(
    menu: QW.QMenu,
    labels_and_copy_texts: collections.abc.Collection[ tuple[ str, str ] ],
    max_allowed: int
):
    
    if len( labels_and_copy_texts ) > max_allowed:
        
        num_to_show = max_allowed - 1
        
    else:
        
        num_to_show = max_allowed
        
    
    for ( label, copy_text ) in list( labels_and_copy_texts )[:num_to_show]:
        
        AppendMenuLabel( menu, label, copy_text = copy_text )
        
    
    if len( labels_and_copy_texts ) > num_to_show:
        
        # maybe one day this becomes a thing that extends the menu to show them all
        
        AppendMenuLabel( menu, '{} more...'.format( len( labels_and_copy_texts ) - num_to_show ) )
        
    
