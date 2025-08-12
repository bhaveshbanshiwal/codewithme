// Display: none when body is loaded
function loaded_(){
    document.getElementById("rounded_loading_").style.cssText = 'display:none;';
}
// To Slide Menu Forwards And BackWards
var dr = true;
function menu_button_clicked()
{   
    if (dr == true)
    {
        document.querySelector(".drop_content").style.cssText = "animation: drop_menu_slide 1s forwards; margin-left:0%;";
        dr = false;
    }
    else
    {
        document.querySelector(".drop_content").style.cssText = "animation: drop_menu_slide_back 1s; margin-left:-80%;";
        dr = true;
    }
}